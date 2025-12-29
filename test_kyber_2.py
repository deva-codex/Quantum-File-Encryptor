
from kyber_py.ml_kem.default_parameters import ML_KEM_1024

k = ML_KEM_1024
pk, sk = k.keygen()
print(f"PK len: {len(pk)}")
print(f"SK len: {len(sk)}")
c, ss_enc = k.encaps(pk)
print(f"C len: {len(c)}")
print(f"SS Enc len: {len(ss_enc)}")
ss_dec = k.decaps(sk, c)
print(f"SS Dec len: {len(ss_dec)}")
print(f"Match: {ss_enc == ss_dec}")
