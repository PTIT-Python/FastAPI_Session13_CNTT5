from sqlalchemy.orm import Session
from model import MenuItem
from exception import DataExist, DatabaseError, DataNotFound

def create_menu_item_service(db: Session, menu_item_data: dict):
    menu_item = db.query(MenuItem).filter(MenuItem.dish_code == menu_item_data["dish_code"]).first()
    
    if menu_item:
        raise DataExist("Menu item đã tồn tại")
    
    try:
        new_menu_item = MenuItem(**menu_item_data)
        
        db.add(new_menu_item)
        db.flush()
        
    except Exception:
        db.rollback()
        raise DatabaseError("Lỗi tạo dữ liệu")
    
    else:
        db.commit()
        db.refresh(new_menu_item)
        
        return new_menu_item
    
def update_menu_item_service(db: Session, menu_item_id: int, menu_item_data: dict):
    menu_item = db.query(MenuItem).filter(MenuItem.id == menu_item_id).first()

    if not menu_item:
        raise DataNotFound("Không tìm thấy dữ liệu")
    
    try:
        for key, value in menu_item_data.items():
            setattr(menu_item, key, value)
            
        db.flush()
        
    except Exception:
        db.rollback()
        raise DatabaseError("Lỗi cập nhật dữ liệu")
    
    else:
        db.commit()
        db.refresh(menu_item)
        return menu_item
    
def delete_menu_item_sesrvice(db: Session, menu_item_id: int):
    menu_item = db.query(MenuItem).filter(MenuItem.id == menu_item_id).first()
    
    if not menu_item:
        raise DataNotFound("Không tìm thấy dữ liệu")
    
    try:
        db.delete(menu_item)
        db.flush()
        
    except Exception as e:
        db.rollback()
        raise DatabaseError(e)

    else:
        db.commit()
