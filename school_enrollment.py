"""Demonstrate school enrollment relationships with SQLAlchemy 2.x."""

from __future__ import annotations

from sqlalchemy import Column, ForeignKey, Table, create_engine, func, select
from sqlalchemy.orm import DeclarativeBase, Mapped, Session, mapped_column, relationship


class Base(DeclarativeBase):
    pass


# The two-column primary key prevents duplicate student-course enrollments.
student_courses = Table(
    "student_courses",
    Base.metadata,
    Column("student_id", ForeignKey("students.id"), primary_key=True),
    Column("course_id", ForeignKey("courses.id"), primary_key=True),
)


class Department(Base):
    __tablename__ = "departments"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str]
    teachers: Mapped[list[Teacher]] = relationship(back_populates="department")


class Teacher(Base):
    __tablename__ = "teachers"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str]
    department_id: Mapped[int] = mapped_column(ForeignKey("departments.id"))
    department: Mapped[Department] = relationship(back_populates="teachers")
    courses: Mapped[list[Course]] = relationship(back_populates="teacher")


class Course(Base):
    __tablename__ = "courses"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str]
    teacher_id: Mapped[int] = mapped_column(ForeignKey("teachers.id"))
    teacher: Mapped[Teacher] = relationship(back_populates="courses")
    students: Mapped[list[Student]] = relationship(
        secondary=student_courses, back_populates="courses"
    )


class Student(Base):
    __tablename__ = "students"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str]
    courses: Mapped[list[Course]] = relationship(
        secondary=student_courses, back_populates="students"
    )


def seed_school(session):
    math = Department(name="Mathematics")
    science = Department(name="Science")
    chen = Teacher(name="Avery Chen", department=math)
    patel = Teacher(name="Meera Patel", department=math)
    rivera = Teacher(name="Sam Rivera", department=science)
    kim = Teacher(name="Robin Kim", department=science)

    algebra = Course(name="Algebra", teacher=chen)
    geometry = Course(name="Geometry", teacher=chen)
    statistics = Course(name="Statistics", teacher=patel)
    biology = Course(name="Biology", teacher=rivera)
    physics = Course(name="Physics", teacher=kim)

    alice = Student(name="Alice", courses=[algebra, biology])
    ben = Student(name="Ben", courses=[algebra, physics])
    cara = Student(name="Cara", courses=[algebra, geometry])
    dev = Student(name="Dev", courses=[algebra, statistics])
    elena = Student(name="Elena", courses=[biology, geometry])
    farah = Student(name="Farah", courses=[biology, physics])
    session.add_all([alice, ben, cara, dev, elena, farah])


def show_names(items):
    return ", ".join(sorted(item.name for item in items)) or "(none)"


def print_reports(session):
    print("1. Departments and their teachers")
    for department in session.scalars(select(Department).order_by(Department.name)):
        print(f"  {department.name}: {show_names(department.teachers)}")

    print("\n2. Teachers and the courses they teach")
    for teacher in session.scalars(select(Teacher).order_by(Teacher.name)):
        print(f"  {teacher.name} ({teacher.department.name}): {show_names(teacher.courses)}")

    print("\n3. Courses and their enrolled students")
    for course in session.scalars(select(Course).order_by(Course.name)):
        print(f"  {course.name} ({course.teacher.name}): {show_names(course.students)}")

    print("\n4. Students and the courses they take")
    for student in session.scalars(select(Student).order_by(Student.name)):
        print(f"  {student.name}: {show_names(student.courses)}")

    print("\n5. Courses with more than 3 students")
    student_count = func.count(Student.id)
    query = (
        select(Course.name, student_count.label("student_count"))
        .join(Course.students)
        .group_by(Course.id, Course.name)
        .having(student_count > 3)
        .order_by(student_count.desc(), Course.name)
    )
    for name, count in session.execute(query):
        print(f"  {name}: {count} students")


def main():
    engine = create_engine("sqlite:///:memory:")
    with engine.connect() as connection:
        connection.exec_driver_sql("PRAGMA foreign_keys = ON")
        connection.commit()
    Base.metadata.create_all(engine)

    with Session(engine) as session:
        seed_school(session)
        session.commit()

    with Session(engine) as session:
        print_reports(session)

    engine.dispose()


if __name__ == "__main__":
    main()
