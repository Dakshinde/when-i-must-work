from datetime import date

from sqlalchemy import select

from app.db.database import SessionLocal
from app.models.employee import Employee
from app.models.brand import Brand
from app.models.process import Process
from app.models.brand_process import BrandProcess
from app.models.assignment import Assignment


EXTRA_ASSIGNMENTS = [
    ("DEMO013", "Minimalist", "ACC"),
    ("DEMO017", "Lenskart", "CS"),
    ("DEMO018", "Lenskart", "RET"),
    ("DEMO019", "The Souled Store", "CS"),
    ("DEMO021", "The Souled Store", "ACC"),
    ("DEMO023", "Wakefit", "CS"),
    ("DEMO025", "Wakefit", "NDR"),
    ("DEMO027", "SUGAR Cosmetics", "CS"),
    ("DEMO029", "SUGAR Cosmetics", "RET"),
    ("DEMO031", "Minimalist", "CS"),
]


def main():
    with SessionLocal() as db:
        with db.begin():
            added = 0

            for employee_code, brand_name, process_code in EXTRA_ASSIGNMENTS:
                employee = db.scalar(
                    select(Employee).where(
                        Employee.employee_code == employee_code
                    )
                )
                brand = db.scalar(
                    select(Brand).where(Brand.name == brand_name)
                )
                process = db.scalar(
                    select(Process).where(Process.code == process_code)
                )

                if not employee or not brand or not process:
                    raise RuntimeError(
                        f"Missing entity for {employee_code}, "
                        f"{brand_name}, {process_code}"
                    )

                bp = db.scalar(
                    select(BrandProcess).where(
                        BrandProcess.brand_id == brand.id,
                        BrandProcess.process_id == process.id,
                    )
                )

                if not bp or not bp.is_active:
                    raise RuntimeError(
                        f"Active BrandProcess not found: "
                        f"{brand_name} / {process_code}"
                    )

                existing = db.scalar(
                    select(Assignment.id).where(
                        Assignment.employee_id == employee.id,
                        Assignment.brand_process_id == bp.id,
                        Assignment.is_active.is_(True),
                        Assignment.start_date <= date(2027, 1, 1),
                    )
                )

                if existing:
                    print(f"Skipped existing: {employee_code} -> {brand_name}/{process_code}")
                    continue

                db.add(
                    Assignment(
                        employee_id=employee.id,
                        brand_process_id=bp.id,
                        start_date=date(2026, 1, 1),
                        end_date=None,
                        is_active=True,
                    )
                )
                added += 1

            # Retain TechNova records but exclude it from active demo scheduling.
            technova = db.scalar(
                select(Brand).where(Brand.name == "TechNova")
            )

            if technova:
                technova.is_active = False

                tech_processes = db.scalars(
                    select(BrandProcess).where(
                        BrandProcess.brand_id == technova.id
                    )
                ).all()

                for bp in tech_processes:
                    bp.is_active = False

        print(f"Additional assignments created: {added}")
        print("TechNova excluded from active scheduling.")
        print("Existing employee and pod records preserved.")


if __name__ == "__main__":
    main()
