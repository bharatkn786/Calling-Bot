
# from fastapi import FastAPI, Request, Response, WebSocket
# from fastapi.responses import HTMLResponse
# from fastapi.templating import Jinja2Templates
# from stream_handler import twilio_stream_websocket

# app = FastAPI()
# templates = Jinja2Templates(directory="templates")


# @app.get("/", response_class=HTMLResponse)
# async def serve_home(request: Request):
#     """Serve home page"""
#     return templates.TemplateResponse("index.html", {"request": request})


# @app.post("/twiml", response_class=Response)
# async def generate_twiml():
#     """Generate TwiML for incoming calls"""
#     stream_url = "wss://concerning-senior-herb-rebecca.trycloudflare.com/twilio-stream"
    
#     twiml = f"""<?xml version="1.0" encoding="UTF-8"?>
# <Response>
#   <Say voice="alice">Hi! This is an AI agent from Chitkara University. How may I help you?</Say>
#   <Start>
#     <Stream url="{stream_url}" />
#   </Start>
#   <Pause length="3600"/>
# </Response>"""
    
#     return Response(content=twiml, media_type="application/xml")


# @app.websocket("/twilio-stream")
# async def twilio_websocket(websocket: WebSocket):
#     # Ensure FastAPI provides a WebSocket instance by annotating the param.
#     return await twilio_stream_websocket(websocket)


# if __name__ == "__main__":
#     import uvicorn
#     print("🚀 Starting Chitkara University AI Voice Assistant Server...")
#     print("📞 Server ready to handle new calls!")
#     uvicorn.run(app, host="0.0.0.0", port=8000)










from fastapi import FastAPI, Request, Response, WebSocket
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates
from stream_handler import twilio_stream_websocket

app = FastAPI()
templates = Jinja2Templates(directory="templates")


@app.get("/", response_class=HTMLResponse)
async def serve_home(request: Request):
    """Serve home page"""
    return templates.TemplateResponse("index.html", {"request": request})


@app.post("/twiml", response_class=Response)
async def generate_twiml():
    """Generate TwiML for incoming calls"""
    stream_url = "wss://beans-adware-vacuum-trans.trycloudflare.com/twilio-stream"
    
    twiml = f"""<?xml version="1.0" encoding="UTF-8"?>
<Response>
  <Say voice="alice">Hi! This is an AI agent from Chitkara University. How may I help you?</Say>
  <Start>
    <Stream url="{stream_url}" />
  </Start>
  <Pause length="3600"/>
</Response>"""
    
    return Response(content=twiml, media_type="application/xml")


@app.websocket("/twilio-stream")
async def twilio_websocket(websocket: WebSocket):
    # Ensure FastAPI provides a WebSocket instance by annotating the param.
    return await twilio_stream_websocket(websocket)


if __name__ == "__main__":
    import uvicorn
    print("🚀 Starting Chitkara University AI Voice Assistant Server...")
    print("📞 Server ready to handle new calls!")
    uvicorn.run(app, host="0.0.0.0", port=8000)
