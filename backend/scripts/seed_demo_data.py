from datetime import date

from sqlalchemy import select

from app.db.database import SessionLocal
from app.models.employee import Employee
from app.models.pod import Pod
from app.models.brand import Brand
from app.models.process import Process
from app.models.brand_process import BrandProcess
from app.models.brand_process_operating_weekday import BrandProcessOperatingWeekday
from app.models.assignment import Assignment
from app.models.weekly_off import WeeklyOff
from app.models.leave import Leave
from app.models.public_holiday import PublicHoliday


BRAND_NAMES = [
    "boAt",
    "Mamaearth",
    "Noise",
    "Lenskart",
    "The Souled Store",
    "Wakefit",
    "SUGAR Cosmetics",
    "Minimalist",
]

PROCESSES = [
    ("CS", "Customer Support"),
    ("ACC", "Abandoned Cart Conversions"),
    ("RET", "Retention"),
    ("NDR", "Non-Delivery Report"),
]

EMPLOYEE_NAMES = [
    "Rohan Mehta", "Ananya Shah", "Karan Desai", "Isha Nair",
    "Aditya Rao", "Meera Joshi", "Arjun Kulkarni", "Sana Khan",
    "Vihaan Kapoor", "Aditi Verma", "Rahul Menon", "Neha Iyer",
    "Dev Malhotra", "Pooja Shah", "Kabir Sethi", "Riya Das",
    "Yash Patil", "Tara Mehta", "Aryan Gupta", "Nisha Rao",
    "Rehan Shaikh", "Diya Kapoor", "Siddharth Jain", "Myra Singh",
    "Aarav Nair", "Kiara Desai", "Ishaan Shah", "Anika Menon",
    "Varun Joshi", "Sara Kulkarni",
]

POD_NAMES = ["Pod Alpha", "Pod Beta", "Pod Gamma", "Pod Delta"]


def get_or_create(db, model, filters, values):
    instance = db.scalar(select(model).filter_by(**filters))
    if instance is None:
        instance = model(**values)
        db.add(instance)
        db.flush()
    return instance


def main():
    with SessionLocal() as db:
        # Prevent accidentally creating duplicate demo employees.
        existing_demo = db.scalar(
            select(Employee.id).where(
                Employee.employee_code.like("DEMO%")
            ).limit(1)
        )

        if existing_demo is not None:
            print("Demo employees already exist. No changes made.")
            print("If you need to update the dataset, inspect the existing records first.")
            return

        db.rollback()
        
        with db.begin():
            # Reuse the existing Alpha pod.
            pods = {}
            for pod_name in POD_NAMES:
                pod = db.scalar(
                    select(Pod).where(Pod.name == pod_name)
                )
                if pod is None and pod_name == "Pod Alpha":
                    raise RuntimeError(
                        "Pod Alpha was not found. Stopping to protect existing data."
                    )
                pods[pod_name] = pod

            # Create all 30 demo employees temporarily inactive.
            employees = []
            for index, name in enumerate(EMPLOYEE_NAMES, start=3):
                employee = Employee(
                    employee_code=f"DEMO{index:03d}",
                    name=name,
                    email=f"demo{index:03d}@example.com",
                    pod_id=None,
                    is_active=False,
                )
                db.add(employee)
                employees.append(employee)

            db.flush()

            # Create missing pods using the first employee as pod lead.
            pod_groups = {
                "Pod Alpha": employees[0:6],
                "Pod Beta": employees[6:14],
                "Pod Gamma": employees[14:22],
                "Pod Delta": employees[22:30],
            }

            for pod_name, group in pod_groups.items():
                pod = pods[pod_name]

                if pod is None:
                    pod = Pod(
                        name=pod_name,
                        lead_employee_id=group[0].id,
                        is_active=True,
                    )
                    db.add(pod)
                    db.flush()
                    pods[pod_name] = pod

                for employee in group:
                    employee.pod_id = pod.id
                    employee.is_active = True

            db.flush()

            # Create or reuse the eight brands.
            brands = {}
            for name in BRAND_NAMES:
                brands[name] = get_or_create(
                    db, Brand,
                    {"name": name},
                    {"name": name, "is_active": True},
                )

            # Create or reuse the four processes.
            processes = {}
            for code, name in PROCESSES:
                processes[code] = get_or_create(
                    db, Process,
                    {"code": code},
                    {
                        "code": code,
                        "name": name,
                        "is_active": True,
                    },
                )

            # Two processes per brand = 16 combinations.
            process_pairs = [
                ("CS", "ACC"),
                ("CS", "RET"),
                ("CS", "NDR"),
                ("CS", "RET"),
                ("CS", "ACC"),
                ("CS", "NDR"),
                ("CS", "RET"),
                ("CS", "ACC"),
            ]

            brand_processes = []

            for index, brand_name in enumerate(BRAND_NAMES):
                for process_code in process_pairs[index]:
                    bp = get_or_create(
                        db,
                        BrandProcess,
                        {
                            "brand_id": brands[brand_name].id,
                            "process_id": processes[process_code].id,
                        },
                        {
                            "brand_id": brands[brand_name].id,
                            "process_id": processes[process_code].id,
                            "min_staff": 1 if index < 2 else 2,
                            "holiday_operating": False,
                            "is_active": True,
                        },
                    )
                    brand_processes.append(bp)

                    # Configure operating weekdays if not already configured.
                    existing_days = db.scalars(
                        select(BrandProcessOperatingWeekday.weekday).where(
                            BrandProcessOperatingWeekday.brand_process_id == bp.id
                        )
                    ).all()

                    if not existing_days:
                        weekdays = range(5) if process_code == "CS" else range(6)
                        for weekday in weekdays:
                            db.add(
                                BrandProcessOperatingWeekday(
                                    brand_process_id=bp.id,
                                    weekday=weekday,
                                )
                            )

            db.flush()

            # Assign all 30 demo employees across the 16 combinations.
            # First four combinations are single-resource assignments.
            group_sizes = [1, 1, 1, 1] + [2] * 12
            group_sizes[4] = 3
            group_sizes[5] = 3

            employee_index = 0
            for bp, group_size in zip(brand_processes, group_sizes):
                for employee in employees[
                    employee_index:employee_index + group_size
                ]:
                    db.add(
                        Assignment(
                            employee_id=employee.id,
                            brand_process_id=bp.id,
                            start_date=date(2026, 1, 1),
                            end_date=None,
                            is_active=True,
                        )
                    )
                employee_index += group_size

            # One weekly off per demo employee.
            for index, employee in enumerate(employees):
                db.add(
                    WeeklyOff(
                        employee_id=employee.id,
                        weekday=index % 7,
                    )
                )

            # Six sample leave records, including pending and approved.
            leave_samples = [
                (0, date(2027, 1, 4), date(2027, 1, 5), "Approved"),
                (3, date(2027, 1, 11), date(2027, 1, 12), "Approved"),
                (8, date(2027, 1, 18), date(2027, 1, 19), "Pending"),
                (12, date(2027, 1, 7), date(2027, 1, 8), "Approved"),
                (19, date(2027, 1, 20), date(2027, 1, 21), "Pending"),
                (25, date(2027, 1, 25), date(2027, 1, 27), "Approved"),
            ]

            for employee_index, start, end, status in leave_samples:
                db.add(
                    Leave(
                        employee_id=employees[employee_index].id,
                        start_date=start,
                        end_date=end,
                        status=status,
                        reason="Demo roster planning",
                    )
                )

            # Add Republic Day only if that date is not already present.
            holiday_date = date(2027, 1, 26)
            existing_holiday = db.scalar(
                select(PublicHoliday).where(
                    PublicHoliday.holiday_date == holiday_date
                )
            )

            if existing_holiday is None:
                db.add(
                    PublicHoliday(
                        name="Republic Day",
                        holiday_date=holiday_date,
                        is_active=True,
                    )
                )

        print("Demo dataset created successfully.")
        print("Employees added: 30")
        print("Total employees expected: 32")
        print("Pods: 4")
        print("Brands: 8")
        print("Processes: 4")
        print("Brand-Process combinations: 16")


if __name__ == "__main__":
    main()
