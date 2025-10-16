import subprocess
import sys
import re

# Run pytest and capture output
result = subprocess.run(
    [sys.executable, "-m", "pytest", "tests/", "-v", "--tb=short"],
    capture_output=True,
    text=True,
    timeout=180
)

output = result.stdout + result.stderr

# Write full output to file for inspection
with open("full_pytest_output.txt", "w", encoding="utf-8") as f:
    f.write(output)

# Count test results
passed = output.count(" PASSED")
failed = output.count(" FAILED")
skipped = output.count(" SKIPPED")
errors = output.count(" ERROR")

# Look for summary line
summary_match = re.search(r'=+ ([\d\w\s,]+) in [\d.]+s', output)
summary_line = summary_match.group(1) if summary_match else "NOT FOUND"

# Find pytest's own count
collected_match = re.search(r'collected (\d+) items?', output)
collected = int(collected_match.group(1)) if collected_match else 0

print(f"\n=== DETAILED TEST ANALYSIS ===")
print(f"Tests collected by pytest: {collected}")
print(f"PASSED (counted in output): {passed}")
print(f"FAILED (counted in output): {failed}")
print(f"SKIPPED (counted in output): {skipped}")
print(f"ERRORS (counted in output): {errors}")
print(f"\nTotal results: {passed + failed + skipped + errors}")
print(f"Missing: {collected - (passed + failed + skipped + errors)} tests")
print(f"\nPytest summary line: {summary_line}")
print(f"\nPass rate: {passed}/{collected} = {100*passed/collected if collected > 0 else 0:.1f}%")
print(f"\nFull output saved to: full_pytest_output.txt")
print(f"=== END ===\n")
