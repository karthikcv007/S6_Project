# ---------------- IMPORTS ----------------
import pandas as pd
from Crypto.Cipher import AES, PKCS1_OAEP
from Crypto.PublicKey import RSA
from Crypto.Random import get_random_bytes
from Crypto.Util.Padding import pad, unpad

# ---------------- STEP 1: LOAD DATASET ----------------
df = pd.read_csv(r"D:\Project_S6\archive\olist_orders_dataset.csv")

print("\n===== ORIGINAL DATASET SAMPLE =====")
print(df.head(10))

# ---------------- STEP 2: PREPROCESSING ----------------
df_selected = df[['order_id', 'customer_id', 'order_status']].copy()

# Remove missing values
df_selected = df_selected.dropna()

# Add Serial Number
df_selected.insert(0, 'SL No', range(1, len(df_selected) + 1))

# Show preprocessed table
print("\n===== PREPROCESSED DATA =====")
print(df_selected.head(20).to_string(index=False))

# Convert to string for encryption
data_string = df_selected.to_csv(index=False)
print("\nTotal Records:", len(df_selected))
print("Original Data Size:", len(data_string), "bytes")

# ---------------- STEP 3: AES ENCRYPTION ----------------
aes_key = get_random_bytes(16)

cipher_aes = AES.new(aes_key, AES.MODE_CBC)
ciphertext = cipher_aes.encrypt(pad(data_string.encode(), AES.block_size))
iv = cipher_aes.iv

print("\nAES Encryption Completed")
print("Encrypted Data Size:", len(ciphertext), "bytes")
# ---------------- STEP 4: RSA KEY GENERATION ----------------
key = RSA.generate(2048)
private_key = key
public_key = key.publickey()

print("RSA Keys Generated")

# ---------------- STEP 5: ENCRYPT AES KEY ----------------
cipher_rsa = PKCS1_OAEP.new(public_key)
encrypted_aes_key = cipher_rsa.encrypt(aes_key)

print("AES Key Encrypted using RSA")

# ---------------- STEP 6: SIMULATE TRANSFER ----------------
received_data = ciphertext
received_key = encrypted_aes_key
received_iv = iv

# ---------------- STEP 7: DECRYPT AES KEY ----------------
cipher_rsa_dec = PKCS1_OAEP.new(private_key)
decrypted_aes_key = cipher_rsa_dec.decrypt(received_key)

print("\nAES Key Decrypted")

# ---------------- STEP 8: DECRYPT DATA ----------------
cipher_aes_dec = AES.new(decrypted_aes_key, AES.MODE_CBC, iv=received_iv)

decrypted_data = unpad(cipher_aes_dec.decrypt(received_data), AES.block_size)
final_data = decrypted_data.decode()

# Convert decrypted string back to DataFrame
from io import StringIO
df_decrypted = pd.read_csv(StringIO(final_data))

# ---------------- STEP 9: SHOW DECRYPTED TABLE ----------------
print("\n===== DECRYPTED DATA =====")
print(df_decrypted.head(20).to_string(index=False))

# ---------------- STEP 10: VERIFY ----------------
if data_string == final_data:
    print("\nSUCCESS: Data decrypted correctly!")
else:
    print("\nERROR: Data mismatch!")

# ---------------- STEP 11: SAVE OUTPUT ----------------
df_decrypted.to_csv("decrypted_output.csv", index=False)