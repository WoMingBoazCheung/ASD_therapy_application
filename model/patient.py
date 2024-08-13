"""
Dataclass for a patient.
"""

from dataclasses import dataclass, field
from datetime import date, timedelta

from model.session import Session


@dataclass
class Patient:
    """
    Dataclass for keeping track of all the data for one patient.
    """
    name: str
    alias: str  # alias of the patient for privacy purposes
    birthday: date

    # Note that the field() function must be used to generate a mutable
    # default value such as an empty list.
    sessions: list[Session] = field(default_factory=list)

    def get_age(self) -> timedelta:
        return date.today() - self.birthday

    def get_age_years(self) -> int:
        year = timedelta(days=365)
        return self.get_age() // year  # full age, does not round up
