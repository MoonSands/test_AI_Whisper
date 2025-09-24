import whisper
import asyncio
from pathlib import Path

model = whisper.load_model('tiny')

async def transcribe_file(file_path):
   
    normalized_path = file_path.replace('/', '/')
    full_path = Path(normalized_path)
    path_for_whisper = fr"{full_path.absolute()}"

    result = await asyncio.get_event_loop().run_in_executor(
        None,
        model.transcribe,
        path_for_whisper
    )
    
    return result
