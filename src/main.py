from .processor import IssueProcessor


def main() -> None:
    processor = IssueProcessor()
    processor.load_from_json("sample_data/issues.json")

    print("=== SUMMARY ===")
    print(processor.summary())

    print("\n=== SORTED BY PRIORITY ===")
    for issue in processor.sorted_by_priority():
        print(f"[{issue.id}] {issue.title} | {issue.priority} | {issue.status}")

    print("\n=== SEARCH 'login' ===")
    for issue in processor.search_by_title("login"):
        print(f"[{issue.id}] {issue.title}")

    print("\n=== LOOKUP ID 2 ===")
    print(processor.find_by_id(2))


if __name__ == "__main__":
    main()