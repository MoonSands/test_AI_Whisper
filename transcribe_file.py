import whisper
import os

async def transcribe_file(file_path):
    
    try:
        norm_path = os.path.normpath(file_path)
   
        if not os.path.exists(norm_path):
            raise FileNotFoundError("File not found")
        
        model = whisper.load_model('tiny')

        result = model.transcribe(file_path)

        return result["segments"]
    
    except Exception as e:
        raise

    
