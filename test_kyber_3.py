
from kyber_py.ml_kem.default_parameters import ML_KEM_1024

k = ML_KEM_1024
pk, sk = k.keygen()
res1, res2 = k.encaps(pk)
print(f"Res1 len: {len(res1)}")
print(f"Res2 len: {len(res2)}")

if len(res1) == 32 and len(res2) > 32:
    print("Format is (SS, Ciphertext)")
    ss_enc = res1
    c = res2
else:
    print("Format is (Ciphertext, SS)")
    c = res1
    ss_enc = res2

try:
    ss_dec = k.decaps(sk, c)
    print(f"Match: {ss_enc == ss_dec}")
except Exception as e:
    print(f"Decaps failed: {e}")
