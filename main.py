from __future__ import annotations

from sqlalchemy import (
    create_engine,
    String,
    Integer,
    Float,
    ForeignKey,
    select,
)
from sqlalchemy.orm import (
    DeclarativeBase,
    Mapped,
    mapped_column,
    relationship,
    Session,
)


engine = create_engine("sqlite:///shop.db", echo=False)


class Base(DeclarativeBase):
    pass


class Category(Base):
    __tablename__ = "categories"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(String(100), nullable=False, unique=True)

    products: Mapped[list["Product"]] = relationship(
        back_populates="category",
        cascade="all, delete",
    )



class Product(Base):
    __tablename__ = "products"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    title: Mapped[str] = mapped_column(String(150), nullable=False)
    price: Mapped[float] = mapped_column(Float, nullable=False)

    category_id: Mapped[int] = mapped_column(
        ForeignKey("categories.id", ondelete="CASCADE"),
        nullable=False,
    )

    category: Mapped["Category"] = relationship(back_populates="products")



def main():
    Base.metadata.create_all(engine)

    with Session(engine) as session:
        electronics = session.scalar(select(Category).where(Category.name == "Elektronika"))
        books = session.scalar(select(Category).where(Category.name == "Kitoblar"))

        if not electronics:
            electronics = Category(name="Elektronika")
            session.add(electronics)

        if not books:
            books = Category(name="Kitoblar")
            session.add(books)

        session.flush()  

        laptop = session.scalar(select(Product).where(Product.title == "Laptop"))
        python_book = session.scalar(select(Product).where(Product.title == "Python Kitob"))

        if not laptop:
            session.add(Product(title="Laptop", price=1000.0, category=electronics))

        if not python_book:
            session.add(Product(title="Python Kitob", price=50.0, category=books))

        session.commit()


        print("\n--- Barcha kategoriyalar ---")
        stmt = select(Category).order_by(Category.id)
        categories = session.execute(stmt).scalars().all()
        for c in categories:
            print(c.name)

        print("\n--- Barcha mahsulotlar ---")
        stmt = select(Product).order_by(Product.id)
        products = session.execute(stmt).scalars().all()
        for p in products:
            print(p.title)

        print("\n--- Elektronika kategoriyasidagi mahsulotlar ---")
        stmt = select(Product).where(Product.category.has(Category.name == "Elektronika"))
        electronics_products = session.execute(stmt).scalars().all()
        for p in electronics_products:
            print(p.title)

        print("\n--- Har bir mahsulotning kategoriyasi ---")
        stmt = select(Product).order_by(Product.id)
        products = session.execute(stmt).scalars().all()
        for p in products:
            print(f"{p.title} → {p.category.name}")


if __name__ == "__main__":
    main()
