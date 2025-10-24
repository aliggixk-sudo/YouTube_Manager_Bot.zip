from sqlalchemy import Column, Integer, String, DateTime
from sqlalchemy.ext.declarative import declarative_base

Base = declarative_base()

class Subscriber(Base):
    __tablename__ = "subscribers"
    id = Column(Integer, primary_key=True)
    telegram_id = Column(Integer, unique=True)
    username = Column(String, unique=True)
    password = Column(String)
    plan = Column(String)
    max_channels = Column(Integer)
    channels_added = Column(Integer, default=0)
    subscription_end = Column(DateTime)
    payment_status = Column(String)

class Channel(Base):
    __tablename__ = "channels"
    id = Column(Integer, primary_key=True)
    channel_id = Column(String, unique=True)
    telegram_id = Column(Integer)
    api_key = Column(String)
    status = Column(String)

class Video(Base):
    __tablename__ = "videos"
    id = Column(Integer, primary_key=True)
    channel_id = Column(Integer)
    title = Column(String)
    description = Column(String)
    video_file = Column(String)
    publish_date = Column(DateTime)
    analytics_data = Column(String)