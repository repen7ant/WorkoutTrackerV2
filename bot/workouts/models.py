from datetime import date, time
from decimal import Decimal

from sqlalchemy import (
    CheckConstraint,
    Date,
    ForeignKey,
    Numeric,
    SmallInteger,
    String,
    Text,
    Time,
)
from sqlalchemy.orm import Mapped, mapped_column

from bot.db.base import Base


class Workout(Base):
    """
    Тренировка пользователя в конкретный день
    """

    __tablename__ = "workouts"
    __table_args__ = (
        CheckConstraint(
            "(start_time IS NULL) = (end_time IS NULL)",
            name="workouts_time_both_or_none_check",
        ),
    )
    id: Mapped[int] = mapped_column(primary_key=True)
    date: Mapped[date] = mapped_column(Date)
    notes: Mapped[str | None] = mapped_column(Text)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), index=True)
    # по часам пользователя, до минуты
    start_time: Mapped[time | None] = mapped_column(Time)
    end_time: Mapped[time | None] = mapped_column(Time)
    # день и неделя программы, по которым записана тренировка
    program_day: Mapped[str | None] = mapped_column(String(32))
    program_week: Mapped[int | None] = mapped_column(SmallInteger)


class WorkoutExercise(Base):
    """
    Упражнение в рамках конкретной тренировки

    Название копируется сюда при сохранении: упражнение могут удалить из
    каталога, а тренировка должна остаться такой, какой была. Тогда
    exercise_id становится NULL, а exercise_name остаётся.
    """

    __tablename__ = "workout_exercises"
    id: Mapped[int] = mapped_column(primary_key=True)
    position: Mapped[int] = mapped_column(SmallInteger)
    workout_id: Mapped[int] = mapped_column(ForeignKey("workouts.id"), index=True)
    exercise_id: Mapped[int | None] = mapped_column(
        ForeignKey("exercises.id", ondelete="SET NULL"), index=True
    )
    exercise_name: Mapped[str] = mapped_column(String(128))
    notes: Mapped[str | None] = mapped_column(Text)


class Set(Base):
    """
    Вес и количество повторений — или время, если подход на время
    """

    __tablename__ = "sets"
    __table_args__ = (
        CheckConstraint(
            "(reps IS NULL) <> (seconds IS NULL)", name="sets_reps_or_seconds_check"
        ),
        CheckConstraint(
            "myo_reps IS NULL OR reps IS NOT NULL", name="sets_myo_needs_reps_check"
        ),
    )
    id: Mapped[int] = mapped_column(primary_key=True)
    workout_exercise_id: Mapped[int] = mapped_column(
        ForeignKey("workout_exercises.id"), index=True
    )
    reps: Mapped[int | None] = mapped_column(SmallInteger)
    seconds: Mapped[int | None] = mapped_column(SmallInteger)
    # добор после короткой паузы: 100x8~2 — reps 8, myo_reps 2
    myo_reps: Mapped[int | None] = mapped_column(SmallInteger)
    weight: Mapped[Decimal | None] = mapped_column(Numeric(5, 2))
