"""Testler için ayrı ve boş bir veritabanı açar. Varsa dokunmaz."""

import os

import psycopg

with psycopg.connect(os.environ["ANA_VERITABANI"], autocommit=True) as bag:
    if not bag.execute("SELECT 1 FROM pg_database WHERE datname = 'siparis_test'").fetchone():
        bag.execute("CREATE DATABASE siparis_test")
