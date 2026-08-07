from fastapi import FastAPI, HTTPException
import subprocess
import os
import threading
import json
from datetime import datetime
import redis



app = FastAPI()


TRAINING_STATUS = {
    'status':'idle', #idle, training, success, failed
    'message':'',
    'accuracy': None,
    'timestamp': None
}


def send_reload_signal():
    r = redis.Redis(host='127.0.0.1', port=6379, db=0)
    r.publish('model_reload', 'reload')
    print("Sent reload signal to workers")


def run_training():
    global TRAINING_STATUS
    TRAINING_STATUS['status'] = 'training'
    TRAINING_STATUS['message']= 'Traning started ...'
    
    try:
        result = subprocess.run(
            ['python', 'train_hybrid_mode.py'], 
            capture_output=True,
            text = True,
            cwd = os.path.dirname(__file__)
            
        )
        
        if result.returncode ==0:
            TRAINING_STATUS['status']= 'success'
            TRAINING_STATUS['message'] = 'Training completed successfully!'
            TRAINING_STATUS['accuracy'] = 0.0
            send_reload_signal()
            
        else:
            TRAINING_STATUS['status'] = 'failed'
            TRAINING_STATUS['message'] = f'Training failed: {result.stderr}'
        
    except Exception as e:
        TRAINING_STATUS['status'] = 'failed'
        TRAINING_STATUS['message'] = str(e)
    finally:
        TRAINING_STATUS['timestamp'] = datetime.now().isoformat()
        
        
@app.post("/train")
def trigger_training():
    if TRAINING_STATUS['status'] =='training':
        raise HTTPException(status_code= 409, detail= "Training already in progress")
    
    thread = threading.Thread(target=run_training)
    thread.start()
    
    return {'message': "Training Started", "status":TRAINING_STATUS['status']}

@app.get("/train/status")
def get_training_status():
    return TRAINING_STATUS

if __name__ == '__main__':
    import uvicorn
    uvicorn.run(app, host = '127.0.0.1', port=8002)
        