"""GSU Smart Campus Scheduler - main menu."""
from modules.m1_prereq import check_prereqs
from modules.m2_logic import run_module2
from modules.m3_exam import run_module3
from modules.m4_route import run_module4
from modules.m5_counting import run_module5


def main():
    while True:
        print("\n--- GSU Smart Campus Scheduler ---")
        print("1. Prerequisite Checker")
        print("2. Logic Rule Validator")
        print("3. Exam Scheduler")
        print("4. Route Finder")
        print("5. Counting Calculator")
        print("0. Exit")
        choice = input("Choose a module: ").strip()
        if choice == "1":
            check_prereqs("A1_prerequisites.csv")
            check_prereqs("A2_cycle_test.csv")
        elif choice == "2":
            run_module2()
        elif choice == "3":
            run_module3()
        elif choice == "4":
            run_module4()
        elif choice == "5":
            run_module5()
        elif choice == "0":
            break
        else:
            print("Invalid choice.")


if __name__ == "__main__":
    main()