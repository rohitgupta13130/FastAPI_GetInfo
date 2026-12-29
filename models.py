
from sqlalchemy import Column, Integer, String, Date
from database import Base

class Contact(Base):

    __tablename__ = "contacts"

    id = Column(Integer, primary_key=True, index=True)

    full_name = Column(String(150), nullable=False)
    gender = Column(String(20), nullable=False)
    date_of_birth = Column(Date, nullable=False)

    profession = Column(String(50), nullable=False)

    college_name = Column(String(200), nullable=True)

    profession_description = Column(
        String(1000),
        nullable=True
    )

    contact_number = Column(String(20), nullable=False)

    contact_address = Column(String(500), nullable=False)
