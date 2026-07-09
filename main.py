from fastapi import FastAPI, Depends, HTTPException, status, Request
from fastapi.responses import JSONResponse
from sqlalchemy import text
from sqlalchemy.orm import Session
from pydantic import BaseModel, ConfigDict
from datetime import datetime
from typing import Optional

from database import get_db
from exception import DataExist, DatabaseError, DataNotFound
import menu_item_service

import logging

logging.basicConfig(
    filename="output.log",
    filemode="a",
    level=logging.DEBUG,
    encoding="utf-8"
)

class MenuItemCreate(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    
    dish_code: str
    dish_name: str
    calorie_count: int
    price: float

class MenuItemUpdate(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    dish_code: Optional[str] = None
    dish_name: Optional[str] = None
    calorie_count: Optional[int] = None
    price: Optional[float] = None
    status: Optional[str] = None

app = FastAPI()

def create_response(status_code, message, data=None, error=None, path=""):
    return JSONResponse(
        status_code=status_code,
        content={
            "statusCode": status_code,
            "message": message,
            "data": data,
            "error": error,
            "path": path,
            "timestamp": datetime.now().isoformat()
        }
    )

# region ==================== Health ====================
@app.get("/health", tags=["Health"])
def get_health():
    return {
        "message": "I'm fine..."
    }

# endregion ========================================================

# region ==================== Database ====================
@app.get("/database", tags=["Database"])
def get_database_health(db: Session = Depends(get_db)):
    try:
        db.execute(text("SELECT 1"))
        
    except Exception as e:
        logging.critical("Lỗi kết nối database thất bại")
        logging.exception(e)
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Kết nối database thất bại")
        
    else:
        logging.info("Kết nối database thành công")
        return {
            "message": "Kết nối database thành công"
        }

# endregion ========================================================

# region ==================== Menu Item ====================

# region ==================== Post Method ====================
@app.post("/menu-items", tags=["Menu Item"])
def create_menu_item(request_body: MenuItemCreate, request: Request, db: Session = Depends(get_db)):
    try:
        new_menu_item = menu_item_service.create_menu_item_service(db, request_body.model_dump())
    
    except DataExist as e:
        logging.error("Menu item đã tồn tại")
        logging.exception(e)
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=str(e))

    except DatabaseError as e:
        logging.error("Lỗi tạo dữ liệu")
        logging.exception(e)
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=str(e))

    else:
        return create_response(
            status_code=status.HTTP_201_CREATED,
            message="Tạo dữ liệu thành công",
            data=MenuItemCreate.model_validate(new_menu_item).model_dump(),
            path=request.url.path
        )

# endregion ========================================================

# region ==================== Put Method ====================
@app.patch("/menu-items/{menu_item_id}", tags=["Menu Item"])
def update_menu_item(menu_item_id: int, request_body: MenuItemUpdate, request: Request, db: Session = Depends(get_db)):
    try:
        menu_item = menu_item_service.update_menu_item_service(db, menu_item_id, request_body.model_dump(exclude_unset=True))
        
    except DataNotFound as e:
        logging.error("Không tìm thấy dữ liệu")
        logging.exception(e)
        
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))
    
    except DatabaseError as e:
        error_message = "Lỗi cập nhật dữ liệu"
        logging.error(error_message)
        logging.exception(e)
        
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=error_message)
    
    else:
        return create_response(
            status_code=status.HTTP_200_OK,
            message="Cập nhật dữ liệu thành công",
            data=MenuItemUpdate.model_validate(menu_item).model_dump(),
            path=request.url.path
        )
    
# endregion ========================================================

# region ==================== Delete Method ====================
@app.delete("/menu-items/{menu_item_id}", tags=["Menu Item"])
def delete_menu_item_by_id(menu_item_id: int, request: Request, db: Session = Depends(get_db)):
    try:
        menu_item_service.delete_menu_item_sesrvice(db, menu_item_id)
    
    except DataNotFound as e:
        logging.error("Không tìm thấy dữ liệu")
        logging.exception(e)
        
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))
    
    except DatabaseError as e:
        error_message = "Lỗi xoá dữ liệu"
        logging.error(error_message)
        logging.exception(e)
        
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=error_message)
    
    else:
        return create_response(
            status_code=status.HTTP_204_NO_CONTENT,
            message="Xoá dữ liệu thành công",
            path=request.url.path
        )

# endregion ========================================================

# endregion ========================================================