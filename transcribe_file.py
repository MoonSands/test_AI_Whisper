import whisper
from pathlib import Path

model = whisper.load_model('tiny')


def transcribe_file(file_path):
   
    full_path = Path(file_path)
    
    full_path = full_path.resolve()
    
    relative_path = full_path.relative_to(Path.cwd())
    
    return model.transcribe(relative_path)
