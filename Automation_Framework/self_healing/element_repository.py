
from sqlalchemy import create_engine, Column, Integer, String, Float, DateTime, JSON
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from datetime import datetime
from typing import Optional

Base = declarative_base()

class ElementLocator(Base):
    __tablename__ = "element_locators"
    id = Column(Integer, primary_key=True)
    locator = Column(String, unique=True, index=True)
    locator_type = Column(String)
    element_description = Column(String)
    page_url_pattern = Column(String)
    confidence_score = Column(Float)
    success_count = Column(Integer, default=0)
    failure_count = Column(Integer, default=0)
    last_successful = Column(DateTime)
    last_failed = Column(DateTime)
    healing_history = Column(JSON)
    extra_metadata = Column(JSON)  # Renamed from 'metadata'
    created_at = Column(DateTime, default=datetime.now)
    updated_at = Column(DateTime, default=datetime.now, onupdate=datetime.now)

class ElementRepository:
    def __init__(self, db_path="sqlite:///element_repository.db"):
        self.engine = create_engine(db_path)
        Base.metadata.create_all(self.engine)
        Session = sessionmaker(bind=self.engine)
        self.session = Session()

    def store(self, locator, element_description, context=None):
        existing = self.session.query(ElementLocator).filter_by(locator=locator).first()
        if existing:
            existing.success_count += 1
            existing.last_successful = datetime.now()
            self.session.commit()
            return existing.id
        new_locator = ElementLocator(
            locator=locator,
            locator_type=context.get("locator_type") if context else None,
            element_description=element_description,
            page_url_pattern=context.get("page_url_pattern") if context else None,
            confidence_score=context.get("confidence_score", 1.0) if context else 1.0,
            success_count=1,
            failure_count=0,
            last_successful=datetime.now(),
            healing_history=[],
            extra_metadata=context if context else {},
        )
        self.session.add(new_locator)
        self.session.commit()
        return new_locator.id

    def update_locator(self, original, healed, confidence, healing_date):
        original_record = self.session.query(ElementLocator).filter_by(locator=original).first()
        if original_record:
            original_record.failure_count += 1
            original_record.last_failed = healing_date
            self.session.commit()
        healed_record = self.session.query(ElementLocator).filter_by(locator=healed).first()
        if healed_record:
            healed_record.confidence_score = confidence
            healed_record.last_successful = healing_date
            self.session.commit()
        else:
            new_locator = ElementLocator(
                locator=healed,
                locator_type=None,
                element_description="Healed locator",
                page_url_pattern=None,
                confidence_score=confidence,
                success_count=0,
                failure_count=0,
                last_successful=healing_date,
                healing_history=[],
                extra_metadata={},
            )
            self.session.add(new_locator)
            self.session.commit()

    def get_best_locator(self, element_description, page_url=None) -> Optional[str]:
        candidates = self.session.query(ElementLocator).filter(
            ElementLocator.element_description.contains(element_description)
        ).all()
        if not candidates:
            return None
        # Score by confidence and success_count
        best = max(candidates, key=lambda l: (l.confidence_score, l.success_count))
        return best.locator
