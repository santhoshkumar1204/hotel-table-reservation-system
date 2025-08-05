import hashlib
import os


class PersistentHashTable:
    def __init__(self, filename='login_data.txt', num_buckets=100):
        self.filename = filename
        self.num_buckets = num_buckets
        self.table = self.load_table()

    def hash_function(self, username):
        print(int(hashlib.sha256(username.encode()).hexdigest(), 16))
        return int(hashlib.sha256(username.encode()).hexdigest(), 16) % self.num_buckets

    def insert(self, username, password):
        index = self.hash_function(username)
        available = True
        # Check if username already exists
        for entry in self.table[index]:
            stored_username, _ = entry.split(':')
            if stored_username == username:
                available = False
        if available:
            # If not found, insert the new username and password
            hashed_pass = self.hash_password(password) #storing hashed password in hased_pass variable
            self.table[index].append(f"{username}:{hashed_pass}") 
            self.save_table()
            return "successfully"
        else:
            return "already"

    def login(self, username, password):
        index = self.hash_function(username)
        for entry in self.table[index]:
            stored_username, stored_password = entry.split(':', 1)
            if stored_username == username:
                if self.verify_password(stored_password, password):
                    return "successfully"
            else:
                return "invalid"
        return "invalid"

    def save_table(self):
        with open(self.filename, 'w') as f:
            for bucket in self.table:
                f.write(','.join(bucket) + '\n')

    def load_table(self):
        table = [[] for _ in range(self.num_buckets)]
        if os.path.exists(self.filename):
            with open(self.filename, 'r') as f:
                for i, line in enumerate(f):
                    if line.strip():
                        table[i] = line.strip().split(',')
        return table
    def hash_password(self, password):
        salt = os.urandom(16)  # Random 16-byte salt
        return salt.hex() + ':' + hashlib.sha256(salt + password.encode()).hexdigest()

    def verify_password(self, stored_hash, password_attempt):
        salt, hashed = stored_hash.split(':')
        rehash = hashlib.sha256(bytes.fromhex(salt) + password_attempt.encode()).hexdigest()
        return rehash == hashed
    