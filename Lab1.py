from compression import zstd
import tarfile
import bz2
import os
import re
import argparse
import time

patterns = {
    'bz2': re.compile(r'\.tar\.bz2$'),
    'zst': re.compile(r'\.tar\.zst$')
}

def detect_format(filename):
    for fmt, pattern in patterns.items():
        if pattern.search(filename):
            return fmt
    raise ValueError(f"Не удалось определить формат файла по имени : {filename}")

def create_tar_from_dir(dir_path,archive_name):
    try:
        fmt ="w:" + detect_format(archive_name)
    except ValueError as e:
        print(f"Ошибка: {e}")
        raise SystemExit

    with tarfile.open(archive_name, fmt) as tar:
            if os.path.isdir(dir_path):
                for item in os.listdir(dir_path):
                    full_path = os.path.join(dir_path,item)
                    tar.add(full_path, arcname=item)
            elif os.path.isfile(dir_path):
                filename = os.path.basename(dir_path)
                tar.add(dir_path,arcname = filename)
        


def extract_tar_to_dir(archive_name,dir_path):
    try:
        fmt = "r:" + detect_format(archive_name)
    except ValueError as e:
        print(f"Ошибка: {e}")
        raise SystemExit
      
    with tarfile.open(archive_name, fmt) as tar:
        tar.extractall(path=dir_path)

def main():
    parser = argparse.ArgumentParser(description="Архиватор и распаковщик")
    parser.add_argument("action", choices=["zip","unzip"], help="Действие: упаковать (zip) или распаковать (unzip)")
    parser.add_argument("source", help="Путь к директории (для архивации) или файлу архива (для распаковки)") 
    parser.add_argument("--destination", required=True , help="Имя файла архива (для архивации) или папка для распаковки")
    parser.add_argument("--benchmark", action="store_true", help="Режим измерения времени") 
    
    
    try:
        args = parser.parse_args()
    except SystemExit as e:
        print("Ошибка неправильные параметры командной строки.")
    

    source = args.source 
    destination = args.destination

    if args.action == "zip":
        if not os.path.exists(source):
            print(f"Указанный путь {source} не является директорией.")
            return
        
        if not destination:
            destination = os.path.join(os.getcwd(), "archive.tar.bz2")
        start_time = time.time()
        create_tar_from_dir(source,destination)
        end_time = time.time()
        print(f"Создан архив по пути: {destination}")

    elif args.action == "unzip":            
        if not os.path.isfile(source):
            print(f"Архив {source} не найден.")
            return
        
        if not os.path.exists(destination):
            os.makedirs(destination)
        start_time = time.time()    
        extract_tar_to_dir(source,destination)  
        end_time = time.time() 
        print(f"Распаковано в:{destination}")
        
    elapsed_time = end_time-start_time

    if args.benchmark:
        print(f"Время выполнения: {elapsed_time:.4f} секунд")
    

if __name__ == '__main__':
    main()

