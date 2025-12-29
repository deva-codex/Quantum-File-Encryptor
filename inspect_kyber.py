
import kyber_py
print(dir(kyber_py))

try:
    from kyber_py.ml_kem import ml_kem
    print("Found ml_kem")
    print(dir(ml_kem))
except ImportError as e:
    print(e)
