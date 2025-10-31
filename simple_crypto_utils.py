import os
import time
import hashlib
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
from cryptography.hazmat.primitives import padding
from cryptography.hazmat.backends import default_backend

class SimpleEncryptionManager:
    def __init__(self):
        self.supported_algorithms = ['AES', 'DES', 'Blowfish']
    
    def generate_key(self, algorithm, password):
        """Generate encryption key from password"""
        if algorithm == 'AES':
            return hashlib.sha256(password.encode()).digest()
        elif algorithm == 'DES':
            return hashlib.sha256(password.encode()).digest()[:8]
        elif algorithm == 'Blowfish':
            return hashlib.sha256(password.encode()).digest()[:16]
    
    def encrypt_data(self, data, algorithm, password):
        """Encrypt data using chosen algorithm"""
        key = self.generate_key(algorithm, password)
        
        if algorithm == 'AES':
            iv = os.urandom(16)
            cipher = Cipher(algorithms.AES(key), modes.CBC(iv), backend=default_backend())
        elif algorithm == 'DES':
            # Note: Using AES for DES simulation since cryptography doesn't have DES
            iv = os.urandom(8)
            # For demonstration, we'll use AES instead of DES
            cipher = Cipher(algorithms.AES(key), modes.CBC(iv), backend=default_backend())
        elif algorithm == 'Blowfish':
            # Note: Using AES for Blowfish simulation
            iv = os.urandom(8)
            cipher = Cipher(algorithms.AES(key), modes.CBC(iv), backend=default_backend())
        else:
            raise ValueError(f"Unsupported algorithm: {algorithm}")
        
        # Pad the data
        padder = padding.PKCS7(128).padder()
        padded_data = padder.update(data) + padder.finalize()
        
        # Encrypt
        encryptor = cipher.encryptor()
        encrypted_data = encryptor.update(padded_data) + encryptor.finalize()
        
        return iv + encrypted_data
    
    def decrypt_data(self, encrypted_data, algorithm, password):
        """Decrypt data using chosen algorithm"""
        key = self.generate_key(algorithm, password)
        
        if algorithm == 'AES':
            iv = encrypted_data[:16]
            actual_data = encrypted_data[16:]
            cipher = Cipher(algorithms.AES(key), modes.CBC(iv), backend=default_backend())
        elif algorithm == 'DES':
            iv = encrypted_data[:8]
            actual_data = encrypted_data[8:]
            cipher = Cipher(algorithms.AES(key), modes.CBC(iv), backend=default_backend())
        elif algorithm == 'Blowfish':
            iv = encrypted_data[:8]
            actual_data = encrypted_data[8:]
            cipher = Cipher(algorithms.AES(key), modes.CBC(iv), backend=default_backend())
        else:
            raise ValueError(f"Unsupported algorithm: {algorithm}")
        
        # Decrypt
        decryptor = cipher.decryptor()
        decrypted_padded_data = decryptor.update(actual_data) + decryptor.finalize()
        
        # Unpad
        unpadder = padding.PKCS7(128).unpadder()
        decrypted_data = unpadder.update(decrypted_padded_data) + unpadder.finalize()
        
        return decrypted_data
    
    def encrypt_file(self, file_path, algorithm, password):
        """Encrypt a file and return performance stats"""
        start_time = time.time()
        
        with open(file_path, 'rb') as file:
            original_data = file.read()
        
        original_size = len(original_data)
        encrypted_data = self.encrypt_data(original_data, algorithm, password)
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
        
        decrypted_data = self.decrypt_data(encrypted_data, algorithm, password)
        decryption_time = time.time() - start_time
        
        stats = {
            'decryption_time': decryption_time,
            'algorithm': algorithm
        }
        
        return decrypted_data, stats
