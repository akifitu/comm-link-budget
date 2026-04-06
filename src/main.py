"""
CLI entry point — run all predefined scenarios and print results.
"""

from scenarios import ALL_SCENARIOS


def main():
    print("\n" + "=" * 58)
    print("  RF LINK BUDGET CALCULATOR — Defense Systems Suite")
    print("=" * 58)

    results = []
    for scenario_fn in ALL_SCENARIOS:
        name, result = scenario_fn()
        print(f"\n>>> {name}")
        result.print_table()
        results.append((name, result))

    print("\n" + "=" * 58)
    print("  SUMMARY")
    print("=" * 58)
    print(f"  {'Scenario':<38} {'Margin':>7}  {'Status'}")
    print("  " + "-" * 54)
    for name, r in results:
        status = "PASS" if r.passes else "FAIL"
        short = name[:38]
        print(f"  {short:<38} {r.link_margin_db:>6.1f}  {status}")
    print("=" * 58)


if __name__ == "__main__":
    main()
