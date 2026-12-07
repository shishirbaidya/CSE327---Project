"""Observer pattern for delivering marketplace events as persisted notifications."""
from dataclasses import dataclass
from threading import RLock
from typing import Protocol

from sqlalchemy.orm import Session

from .models import Notification, NotificationType


@dataclass(frozen=True)
class NotificationEvent:
    account_id: int
    event_type: NotificationType
    message: str
    link: str


class Observer(Protocol):
    def update(self, db: Session, event: NotificationEvent) -> None: ...


class Subject:
    """Publishes an event to a snapshot of its current subscribers."""

    def __init__(self):
        self._observers: list[Observer] = []
        self._lock = RLock()

    def subscribe(self, observer: Observer) -> None:
        with self._lock:
            if observer not in self._observers:
                self._observers.append(observer)

    def unsubscribe(self, observer: Observer) -> None:
        with self._lock:
            if observer in self._observers:
                self._observers.remove(observer)

    def notify(self, db: Session, event: NotificationEvent) -> None:
        with self._lock:
            observers = tuple(self._observers)
        for observer in observers:
            observer.update(db, event)


class InAppNotificationObserver:
    """Subscriber that records the event for the recipient in the current transaction."""

    def update(self, db: Session, event: NotificationEvent) -> None:
        db.add(Notification(
            account_id=event.account_id,
            event_type=event.event_type,
            message=event.message,
            link=event.link,
        ))


marketplace_events = Subject()
marketplace_events.subscribe(InAppNotificationObserver())
