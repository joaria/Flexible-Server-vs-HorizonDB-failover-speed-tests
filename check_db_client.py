import importlib.util
print('psycopg2', importlib.util.find_spec('psycopg2'))
print('psycopg', importlib.util.find_spec('psycopg'))
