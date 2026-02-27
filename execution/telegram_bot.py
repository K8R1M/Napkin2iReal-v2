import os
import json
import logging
import asyncio
from dotenv import load_dotenv
from telegram import Update, constants
from telegram.ext import ApplicationBuilder, ContextTypes, MessageHandler, filters

# Import our Workflows
from workflow_extractor import GridExtractor
from workflow_generator import IRealGenerator
from image_preprocessor import optimize_in_place

# Load environment variables
load_dotenv()

# Setup logging
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)

class NapkinBot:
    def __init__(self):
        self.token = os.getenv("TELEGRAM_BOT_TOKEN")
        if not self.token:
            raise ValueError("TELEGRAM_BOT_TOKEN not found in .env")
            
        self.extractor = GridExtractor()
        self.generator = IRealGenerator()

    async def handle_photo(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Processes incoming photos."""
        user = update.effective_user
        logging.info(f"User {user.username} ({user.id}) sent a photo.")
        
        # 1. Send "Processing..." status
        await context.bot.send_chat_action(chat_id=update.effective_chat.id, action=constants.ChatAction.TYPING)
        status_msg = await update.message.reply_text("📥 Image received! Analyzing with Gemini 2.5 Flash...")

        try:
            # 2. Download the photo
            photo_file = await update.message.photo[-1].get_file()
            tmp_path = f"../.tmp/incoming_{user.id}_{int(asyncio.get_event_loop().time())}.jpg"
            await photo_file.download_to_drive(tmp_path)
            
            # 2b. Preprocess image for optimal OCR
            await status_msg.edit_text("🔍 Optimizing image for analysis...")
            loop = asyncio.get_event_loop()
            await loop.run_in_executor(None, optimize_in_place, tmp_path)
            
            # DEBUG: Copy processed image for inspection
            import shutil
            processed_folder = "../processed_images"
            os.makedirs(processed_folder, exist_ok=True)
            processed_copy = os.path.join(processed_folder, f"processed_{user.id}_{int(asyncio.get_event_loop().time())}.jpg")
            shutil.copy(tmp_path, processed_copy)
            print(f"Processed image saved to: {processed_copy}")
            
            # 3. Trigger Workflow A: Extractor
            await status_msg.edit_text("🧠 Extracting chord grid layout...")
            # Note: extractor.extract_grid is synchronous (Vertex AI block)
            # Running in executor to prevent blocking event loop
            loop = asyncio.get_event_loop()
            grid_data = await loop.run_in_executor(None, self.extractor.extract_grid, tmp_path)
            
            # DEBUG: Write extractor output to file for inspection (TEMPORARY)
            with open("../debug_extractor_output.json", "w", encoding="utf-8") as debug_file:
                json.dump(grid_data, debug_file, indent=2, ensure_ascii=False)
            
            if "error" in grid_data:
                await status_msg.edit_text(f"❌ Extraction error: {grid_data['error']}")
                return

            # 4. Trigger Workflow B: Generator
            await status_msg.edit_text("🎼 Generating iReal Pro chart...")
            ireal_result = self.generator.generate_ireal_string(grid_data)
            
            title = grid_data.get("title", "Untitled")
            composer = grid_data.get("composer", "Unknown")
            uri = ireal_result.get("uri")

            if "error" in ireal_result:
                logging.error(f"Generator Error: {ireal_result['error']}")
                await status_msg.edit_text(f"❌ Generator error: {ireal_result['error']}")
            # 5. Generate HTML File (Logic in Workflow B)
            html_path = self.generator.generate_html_file(grid_data, ireal_result, "../.tmp")

            # 6. Reply with File & Result
            usage = grid_data.get("metadata", {}).get("usage", {})
            p_tokens = usage.get('prompt_tokens', 0)
            c_tokens = usage.get('candidate_tokens', 0)
            t_tokens = usage.get('total_tokens', 0)
            
            # Cost Calculation
            is_lite = "lite" in grid_data.get("metadata", {}).get("model_used", "")
            cost_per_m = 0.10 if is_lite else 0.30
            est_cost = ((p_tokens + c_tokens) / 1_000_000) * cost_per_m
            
            tokens_msg = f"\n\n_Prompt: {p_tokens} | Output: {c_tokens}_"
            tokens_msg += f"\n_Est. Cost: ${est_cost:.5f}_"
            
            # Log full details (extract safe_title from html_path or use title)
            log_title = os.path.basename(html_path)
            logging.info(f"Usage for {log_title}: Prompt={p_tokens}, Cand={c_tokens}, Total={t_tokens}, Cost=${est_cost:.6f}")
            
            await update.message.reply_document(
                document=open(html_path, "rb"),
                filename=os.path.basename(html_path),
                caption=f"✅ *Success!*\n*Title:* {title}\n*Composer:* {composer}{tokens_msg}",
                parse_mode=constants.ParseMode.MARKDOWN
            )
            
            # Cleanup
            if os.path.exists(tmp_path): os.remove(tmp_path)
            if os.path.exists(html_path): os.remove(html_path)
            await status_msg.delete()

        except Exception as e:
            logging.error(f"Error handling photo: {e}")
            await status_msg.edit_text(f"🆘 Something went wrong: {str(e)}")

    def run(self):
        """Starts the bot."""
        logging.info("Starting Telegram Bot...")
        app = ApplicationBuilder().token(self.token).build()
        
        # Add handler for photos
        app.add_handler(MessageHandler(filters.PHOTO, self.handle_photo))
        
        app.run_polling()

if __name__ == "__main__":
    import sys
    # PID File Logic
    # Simpler cross-platform approach: PID file
    
    PID_FILE = "bot.pid"
    
    if os.path.exists(PID_FILE):
        try:
            with open(PID_FILE, "r") as f:
                old_pid = int(f.read())
            # Check if process exists
            import psutil
            if psutil.pid_exists(old_pid):
                print(f"Bot is already running (PID {old_pid}). Exiting.")
                sys.exit(0)
            else:
                 print("Found stale PID file. Overwriting.")
        except:
            pass
            
    with open(PID_FILE, "w") as f:
        f.write(str(os.getpid()))
        
    try:
        bot = NapkinBot()
        bot.run()
    finally:
        if os.path.exists(PID_FILE):
            os.remove(PID_FILE)
