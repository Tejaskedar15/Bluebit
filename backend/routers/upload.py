"""File upload handlers using MongoDB GridFS."""
from fastapi import APIRouter, UploadFile, File, HTTPException
import motor.motor_asyncio
from typing import List

from database import db

# Initialize GridFS bucket
# This lazily gets created upon first usage or connection
fs = motor.motor_asyncio.AsyncIOMotorGridFSBucket(db)

router = APIRouter()


@router.post("/upload")
async def upload_files(files: List[UploadFile] = File(...)):
    """
    Accepts multiple file uploads and streams them into MongoDB GridFS.
    Returns a list of inserted file_ids.
    """
    file_ids = []
    
    if not files:
        raise HTTPException(status_code=400, detail="No files provided")
        
    for file in files:
        try:
            # We must await the Async Motor GridFS upload_from_stream
            # We first read the file, then upload it
            contents = await file.read()
            grid_id = await fs.upload_from_stream(
                file.filename,
                contents,
                metadata={"content_type": file.content_type}
            )
            file_ids.append(str(grid_id))
        except Exception as e:
            raise HTTPException(status_code=500, detail=f"Failed to upload {file.filename}: {str(e)}")
            
    return {"file_ids": file_ids}

@router.get("/download/{file_id}")
async def download_file(file_id: str):
    """
    For potential future use: Allows the admin to retrieve/download attached documents.
    """
    from bson import ObjectId
    from fastapi.responses import StreamingResponse
    import io
    
    try:
        obj_id = ObjectId(file_id)
        # Check if exists
        cursor = fs.find({"_id": obj_id})
        docs = await cursor.to_list(length=1)
        
        if not docs:
            raise HTTPException(status_code=404, detail="File not found")
            
        file_doc = docs[0]
        filename = file_doc.filename
        content_type = file_doc.metadata.get("content_type", "application/octet-stream")
        
        # Download into memory stream (For massive files, chunked streaming is better, but this suffices for images/PDFs)
        stream = io.BytesIO()
        await fs.download_to_stream(obj_id, stream)
        stream.seek(0)
        
        return StreamingResponse(
            stream, 
            media_type=content_type, 
            headers={"Content-Disposition": f'attachment; filename="{filename}"'}
        )
            
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Invalid file retrieval: {str(e)}")
