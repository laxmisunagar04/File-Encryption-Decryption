import os
import time
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
from cryptography.hazmat.primitives import padding
from cryptography.hazmat.backends import default_backend
from Crypto.Cipher import DES, Blowfish
from Crypto.Util.Padding import pad, unpad
import hashlib

class EncryptionManager:
    def __init__(self):
        self.supported_algorithms = {
            'AES': 'AES-256-CBC',
            'DES': 'DES-CBC',
            'Blowfish': 'Blowfish-CBC'
        }
    
    def generate_key(self, algorithm, password):
        """Generate encryption key from password"""
        if algorithm == 'AES':
            # AES-256 requires 32 bytes key
            return hashlib.pbkdf2_hmac('sha256', password.encode(), b'salt', 100000, 32)
        elif algorithm == 'DES':
            # DES requires 8 bytes key
            return hashlib.pbkdf2_hmac('sha256', password.encode(), b'salt', 100000, 8)
        elif algorithm == 'Blowfish':
            # Blowfish key can be variable length, we'll use 16 bytes
            return hashlib.pbkdf2_hmac('sha256', password.encode(), b'salt', 100000, 16)
    
    def encrypt_aes(self, data, password):
        """Encrypt data using AES-256-CBC"""
        key = self.generate_key('AES', password)
        iv = os.urandom(16)
        
        # Pad the data
        padder = padding.PKCS7(128).padder()
        padded_data = padder.update(data) + padder.finalize()
        
        # Encrypt
        cipher = Cipher(algorithms.AES(key), modes.CBC(iv), backend=default_backend())
        encryptor = cipher.encryptor()
        encrypted_data = encryptor.update(padded_data) + encryptor.finalize()
        
        return iv + encrypted_data
    
    def decrypt_aes(self, encrypted_data, password):
        """Decrypt data using AES-256-CBC"""
        key = self.generate_key('AES', password)
        iv = encrypted_data[:16]
        actual_data = encrypted_data[16:]
        
        # Decrypt
        cipher = Cipher(algorithms.AES(key), modes.CBC(iv), backend=default_backend())
        decryptor = cipher.decryptor()
        decrypted_padded_data = decryptor.update(actual_data) + decryptor.finalize()
        
        # Unpad
        unpadder = padding.PKCS7(128).unpadder()
        decrypted_data = unpadder.update(decrypted_padded_data) + unpadder.finalize()
        
        return decrypted_data
    
    def encrypt_des(self, data, password):
        """Encrypt data using DES-CBC"""
        key = self.generate_key('DES', password)
        iv = os.urandom(8)
        
        # Pad data
        padded_data = pad(data, 8)
        
        # Encrypt
        cipher = DES.new(key, DES.MODE_CBC, iv)
        encrypted_data = cipher.encrypt(padded_data)
        
        return iv + encrypted_data
    
    def decrypt_des(self, encrypted_data, password):
        """Decrypt data using DES-CBC"""
        key = self.generate_key('DES', password)
        iv = encrypted_data[:8]
        actual_data = encrypted_data[8:]
        
        # Decrypt
        cipher = DES.new(key, DES.MODE_CBC, iv)
        decrypted_padded_data = cipher.decrypt(actual_data)
        
        # Unpad
        decrypted_data = unpad(decrypted_padded_data, 8)
        
        return decrypted_data
    
    def encrypt_blowfish(self, data, password):
        """Encrypt data using Blowfish-CBC"""
        key = self.generate_key('Blowfish', password)
        iv = os.urandom(8)
        
        # Pad data
        padded_data = pad(data, 8)
        
        # Encrypt
        cipher = Blowfish.new(key, Blowfish.MODE_CBC, iv)
        encrypted_data = cipher.encrypt(padded_data)
        
        return iv + encrypted_data
    
    def decrypt_blowfish(self, encrypted_data, password):
        """Decrypt data using Blowfish-CBC"""
        key = self.generate_key('Blowfish', password)
        iv = encrypted_data[:8]
        actual_data = encrypted_data[8:]
        
        # Decrypt
        cipher = Blowfish.new(key, Blowfish.MODE_CBC, iv)
        decrypted_padded_data = cipher.decrypt(actual_data)
        
        # Unpad
        decrypted_data = unpad(decrypted_padded_data, 8)
        
        return decrypted_data
    
    def encrypt_file(self, file_path, algorithm, password):
        """Encrypt a file and return performance stats"""
        start_time = time.time()
        
        with open(file_path, 'rb') as file:
            original_data = file.read()
        
        original_size = len(original_data)
        
        if algorithm == 'AES':
            encrypted_data = self.encrypt_aes(original_data, password)
        elif algorithm == 'DES':
            encrypted_data = self.encrypt_des(original_data, password)
        elif algorithm == 'Blowfish':
            encrypted_data = self.encrypt_blowfish(original_data, password)
        else:
            raise ValueError(f"Unsupported algorithm: {algorithm}")
        
        encryption_time = time.time() - start_time
        encrypted_size = len(encrypted_data)
        
        stats = {
            'original_size': original_size,
            'encrypted_size': encrypted_size,
            'encryption_time': encryption_time,
            'algorithm': algorithm
        }
        
        return encrypted_data, stats
    
    def decrypt_file(self, file_path, algorithm, password):
        """Decrypt a file and return performance stats"""
        start_time = time.time()
        
        with open(file_path, 'rb') as file:
            encrypted_data = file.read()
        
        if algorithm == 'AES':
            decrypted_data = self.decrypt_aes(encrypted_data, password)
        elif algorithm == 'DES':
            decrypted_data = self.decrypt_des(encrypted_data, password)
        elif algorithm == 'Blowfish':
            decrypted_data = self.decrypt_blowfish(encrypted_data, password)
        else:
            raise ValueError(f"Unsupported algorithm: {algorithm}")
        
        decryption_time = time.time() - start_time
        
        stats = {
            'decryption_time': decryption_time,
            'algorithm': algorithm
        }
        
        return decrypted_data, stats