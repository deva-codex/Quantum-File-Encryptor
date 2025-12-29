
import sys
import os

print(f"Python Info: {sys.version}")

try:
    import oqs
    print("STATUS: liboqs-python IS installed. (FIPS 203 compliant)")
except ImportError:
    print("STATUS: liboqs-python is NOT installed.")

try:
    import kyber
    print("STATUS: kyber (original) IS installed.")
except ImportError:
    pass

try:
    import kyber_py
    print("STATUS: kyber-py (py3-kyber_py) IS installed. (Pure Python fallback)")
except ImportError:
    print("STATUS: kyber libraries are NOT installed.")

# Check secure_vault_quantum check logic
try:
    sys.path.append(os.getcwd())
    import secure_vault_quantum
    print(f"\nRuntime Provider Detection: {secure_vault_quantum.MLKEM_PROVIDER}")
    if secure_vault_quantum.MLKEM_PROVIDER == "simulated":
        print("CRITICAL: System is running in SIMULATED mode. NO QUANTUM PROTECTION.")
    else:
        print(f"System is using meaningful PQC provider: {secure_vault_quantum.MLKEM_PROVIDER}")
except ImportError as e:
    print(f"Could not import secure_vault_quantum: {e}")
except Exception as e:
    print(f"Error checking vault: {e}")
