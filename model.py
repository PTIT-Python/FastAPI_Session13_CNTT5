from sqlalchemy import Integer, String, Float
from sqlalchemy.orm import Mapped, mapped_column
from database import Base, engine

class MenuItem(Base):
    __tablename__ = "menu_items"
    
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    dish_code: Mapped[str] = mapped_column(String(50), unique=True, nullable=False, index=True)
    dish_name: Mapped[str] = mapped_column(String(100), nullable=False)
    calorie_count: Mapped[int] = mapped_column(Integer, nullable=False)
    price: Mapped[float] = mapped_column(Float, nullable=False)
    status: Mapped[str] = mapped_column(String(30), default="AVAILABLE", nullable=False)
    
Base.metadata.create_all(engine)
