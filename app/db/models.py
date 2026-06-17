from datetime import datetime
from sqlalchemy import Boolean, Column, DateTime, ForeignKey, Integer, String, Text, JSON, Float
from sqlalchemy.orm import relationship

from app.db.base import Base


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(120), nullable=False)
    phone_number = Column(String(40), unique=True, nullable=False)
    timezone = Column(String(40), nullable=False, default="UTC")
    digest_time = Column(String(20), nullable=False, default="08:00")
    alert_limit_per_hour = Column(Integer, nullable=False, default=10)
    default_digest_time = Column(String(20), nullable=False, default="08:00")
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    preferences = relationship("UserPreference", back_populates="user")
    feedback = relationship("Feedback", back_populates="user")
    saved_articles = relationship("SavedArticle", back_populates="user")
    drafts = relationship("Draft", back_populates="user")
    writing_samples = relationship("WritingSample", back_populates="user")
    alert_queue = relationship("AlertQueue", back_populates="user")
    sent_alerts = relationship("SentAlert", back_populates="user")
    hourly_send_counters = relationship("HourlySendCounter", back_populates="user")


class Source(Base):
    __tablename__ = "sources"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(180), nullable=False)
    platform = Column(String(80), nullable=False)
    type = Column(String(80), nullable=False)
    url = Column(String(1024), nullable=False)
    category = Column(String(80), nullable=False)
    source_type = Column(String(80), nullable=False, default="rss")
    tier = Column(Integer, nullable=False, default=3)
    priority = Column(Integer, default=1)
    check_frequency_minutes = Column(Integer, nullable=False, default=30)
    send_policy = Column(String(80), nullable=False, default="send_if_related")
    enabled = Column(Boolean, default=True)
    last_checked_at = Column(DateTime)
    last_success_at = Column(DateTime)
    failure_count = Column(Integer, default=0)
    last_fetched_at = Column(DateTime)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    articles = relationship("Article", back_populates="source")
    health = relationship("SourceHealth", back_populates="source", uselist=False)


class Article(Base):
    __tablename__ = "articles"

    id = Column(Integer, primary_key=True, index=True)
    source_id = Column(Integer, ForeignKey("sources.id"), nullable=False)
    title = Column(String(512), nullable=False)
    url = Column(String(1024), nullable=False, unique=True)
    canonical_url = Column(String(1024), nullable=True)
    author = Column(String(256), nullable=True)
    published_at = Column(DateTime, nullable=True)
    detected_at = Column(DateTime, nullable=False, default=datetime.utcnow)
    raw_text = Column(Text, nullable=True)
    excerpt = Column(Text, nullable=True)
    summary = Column(Text, nullable=True)
    why_it_matters = Column(Text, nullable=True)
    tags = Column(JSON, nullable=True)
    company = Column(String(120), nullable=True)
    topic = Column(String(120), nullable=True)
    embedding = Column(JSON, nullable=True)
    content_hash = Column(String(128), nullable=True, index=True)
    popularity_score = Column(Float, nullable=True)
    quality_score = Column(Float, nullable=True)
    score = Column(Float, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    source = relationship("Source", back_populates="articles")
    feedback = relationship("Feedback", back_populates="article")
    saved_by = relationship("SavedArticle", back_populates="article")
    drafts = relationship("Draft", back_populates="article")
    chunks = relationship("ArticleChunk", back_populates="article")
    cluster_items = relationship("StoryClusterItem", back_populates="article")


class ArticleChunk(Base):
    __tablename__ = "article_chunks"

    id = Column(Integer, primary_key=True, index=True)
    article_id = Column(Integer, ForeignKey("articles.id"), nullable=False)
    chunk_index = Column(Integer, nullable=False)
    chunk_text = Column(Text, nullable=False)
    embedding = Column(JSON, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    article = relationship("Article", back_populates="chunks")


class StoryCluster(Base):
    __tablename__ = "story_clusters"

    id = Column(Integer, primary_key=True, index=True)
    main_article_id = Column(Integer, ForeignKey("articles.id"), nullable=True)
    title = Column(String(512), nullable=False)
    company = Column(String(120), nullable=True)
    topic = Column(String(120), nullable=True)
    cluster_summary = Column(Text, nullable=True)
    cluster_embedding = Column(JSON, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    items = relationship("StoryClusterItem", back_populates="cluster")


class StoryClusterItem(Base):
    __tablename__ = "story_cluster_items"

    id = Column(Integer, primary_key=True, index=True)
    cluster_id = Column(Integer, ForeignKey("story_clusters.id"), nullable=False)
    article_id = Column(Integer, ForeignKey("articles.id"), nullable=False)
    relation_type = Column(String(80), nullable=False)
    relation_score = Column(Float, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    cluster = relationship("StoryCluster", back_populates="items")
    article = relationship("Article", back_populates="cluster_items")


class AlertQueue(Base):
    __tablename__ = "alert_queue"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    article_id = Column(Integer, ForeignKey("articles.id"), nullable=False)
    cluster_id = Column(Integer, ForeignKey("story_clusters.id"), nullable=True)
    priority_level = Column(Integer, nullable=False, default=1)
    alert_score = Column(Float, nullable=True)
    status = Column(String(40), nullable=False, default="queued")
    reason = Column(String(255), nullable=True)
    send_after = Column(DateTime, nullable=True)
    sent_at = Column(DateTime, nullable=True)
    expires_at = Column(DateTime, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    user = relationship("User", back_populates="alert_queue")
    article = relationship("Article")
    cluster = relationship("StoryCluster")


class SentAlert(Base):
    __tablename__ = "sent_alerts"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    article_id = Column(Integer, ForeignKey("articles.id"), nullable=False)
    cluster_id = Column(Integer, ForeignKey("story_clusters.id"), nullable=True)
    sent_at = Column(DateTime, default=datetime.utcnow)
    whatsapp_message_id = Column(String(256), nullable=True)
    alert_type = Column(String(80), nullable=False, default="automatic")
    user_action = Column(String(80), nullable=True)

    user = relationship("User", back_populates="sent_alerts")
    article = relationship("Article")
    cluster = relationship("StoryCluster")


class HourlySendCounter(Base):
    __tablename__ = "hourly_send_counters"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    hour_start = Column(DateTime, nullable=False)
    sent_count = Column(Integer, nullable=False, default=0)
    limit_count = Column(Integer, nullable=False, default=10)

    user = relationship("User", back_populates="hourly_send_counters")


class UserPreference(Base):
    __tablename__ = "user_preferences"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    topic = Column(String(120), nullable=False)
    weight = Column(Float, nullable=False, default=1.0)
    embedding = Column(JSON, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    user = relationship("User", back_populates="preferences")


class Feedback(Base):
    __tablename__ = "feedback"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    article_id = Column(Integer, ForeignKey("articles.id"), nullable=False)
    cluster_id = Column(Integer, ForeignKey("story_clusters.id"), nullable=True)
    action = Column(String(80), nullable=False)
    feedback_text = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    user = relationship("User", back_populates="feedback")
    article = relationship("Article", back_populates="feedback")
    cluster = relationship("StoryCluster")


class SavedArticle(Base):
    __tablename__ = "saved_articles"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    article_id = Column(Integer, ForeignKey("articles.id"), nullable=False)
    notes = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    user = relationship("User", back_populates="saved_articles")
    article = relationship("Article", back_populates="saved_by")


class WritingSample(Base):
    __tablename__ = "writing_samples"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    platform = Column(String(80), nullable=False)
    title = Column(String(256), nullable=True)
    text = Column(Text, nullable=False)
    tone_tags = Column(JSON, nullable=True)
    embedding = Column(JSON, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    user = relationship("User", back_populates="writing_samples")


class Draft(Base):
    __tablename__ = "drafts"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    article_id = Column(Integer, ForeignKey("articles.id"), nullable=False)
    cluster_id = Column(Integer, ForeignKey("story_clusters.id"), nullable=True)
    draft_type = Column(String(80), nullable=False)
    draft_text = Column(Text, nullable=False)
    status = Column(String(40), nullable=False, default="created")
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    user = relationship("User", back_populates="drafts")
    article = relationship("Article", back_populates="drafts")
    cluster = relationship("StoryCluster")


class SourceHealth(Base):
    __tablename__ = "source_health"

    id = Column(Integer, primary_key=True, index=True)
    source_id = Column(Integer, ForeignKey("sources.id"), nullable=False)
    last_checked_at = Column(DateTime)
    last_success_at = Column(DateTime)
    failure_count = Column(Integer, default=0)
    average_latency_ms = Column(Float, nullable=True)
    health_score = Column(Float, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    source = relationship("Source", back_populates="health")
