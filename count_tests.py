import subprocess
import sys

# Run pytest and capture output
result = subprocess.run(
    [sys.executable, "-m", "pytest", "tests/", "-v", "--tb=no"],
    capture_output=True,
    text=True
)

output = result.stdout + result.stderr

# Count occurrences
passed = output.count(" PASSED")
failed = output.count(" FAILED")
skipped = output.count(" SKIPPED")
errors = output.count(" ERROR")

print(f"\n=== ACTUAL TEST RESULTS ===")
print(f"Total tests collected: 177")
print(f"PASSED: {passed}")
print(f"FAILED: {failed}")
print(f"SKIPPED: {skipped}")
print(f"ERRORS: {errors}")
print(f"\nPass rate: {passed}/177 = {100*passed/177:.1f}%")
print(f"\n=== END ===")
