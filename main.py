import os
import sys
import subprocess
import tempfile
import zipfile
import requests

GITHUB_USER = "qqvex"
API_URL = f"https://api.github.com/users/{GITHUB_USER}/repos"

C_RESET = "\033[0m"
C_BLUE = "\033[94m"
C_GREEN = "\033[92m"
C_YELLOW = "\033[93m"
C_RED = "\033[91m"
C_CYAN = "\033[96m"
C_GRAY = "\033[90m"

ART = r"""
                                                                        .=##=.                                                                        
                                                                        -%%%%-                                                                        
                                                                         :**:                                                                         
                                                      -#%%+.              ::              .+%%#:                                                      
                                                      =%%%#:              ::              :#%%%=                                                      
                                                       .-:  :-.           ::           .-:  :-.                                                       
                                                        :.      ::        ::        ::.     .:                                                        
                                                        :.        .::.    -:    .::.        .:                                                        
                                                        :.            .-=#%%#=-.            .:                                                        
                                          ..            :.             :#%%%@#:             .:            .:                                          
                                        -%%%#-          :.            .-=#%%#=-.            .:          -#%%%-                                        
                                        .#%%#=.         :.         .-.    ::    .-.         .:         .=#%%#.                                        
                                               -+-      :.     .-:        ::        :-.     .:      :=:  :                                            
                                                  .-=:.+#*-.::.           ::           .::.-*#+.:=-.    :.                                            
                                                     :%%%%%*              ::              *%%%%%:      :.                                             
                                                     :%%%%%*.             -:             .*%%%%%:     -                                               
                                                 .::   .=-. .-+:          ::          :+-. .:-.   ::::.                                               
                                              ::.       :.     .:--.      --      .--:.             ::::                                              
                                           ::.          :.         .==.:*%%%%*:.==.                ..   .::.                                          
                                   -#%%*-.              :.            =%%%@@@@%=                  ::        .-*%%#-                                   
                                   +%%%%:               :.            +%@%%%@%%+                 :.          .%%%%*                                   
                                    :--..::.            :.          .:=*%%%%%%*=:.              ..        .::..-=:                                    
                                            .::         :.       .-+:   .-**-.   :+-.          .:      ::.                                            
                                                .-.     :.    :=-.        -:        .-=:      .:   .-.                                                
                                                   .::=#%%*--:.           ::           .:--*%%%=::.                                                   
                                                     :%%%%%#              ::              #%%%%%:                                                     
                                                    :+*%%%%=-             ::             :=%%%%*+:                                                    
                                                .--..   -.    .:.         ::         .:.    .-    .--.                                                
                                         :+=::-=.       :.       .:..     ::     ..:.       .:       .=-::=+:                                         
                                        =%%%%-          :.           :-..-##- .::           .:          =%%%%=                                        
                                         +##=           :.             :#%%%%#:             .:          .=##+                                         
                                                        :.             :*%%%%*:             .:                                                        
                                                        :.          .:.  .--.  .:.          .:                                                        
                                                        :.      .::                ::.      .:                                                        
                                                        :.   .:.                      .:.   .:                                                        
                                                      :#%%*-.                            .-*%%%:                                                      
                                                      +%@%#:                              :#%%%+                                                      
                                                       .::.                                .::.                                                       
                                                                                                                                                      
                                                                                                                                                      
                                                                                                                                                      
                                                                                                                                                      
                                                          ::                                                                                          
                                                         -%%-           .+%*.                              :%%:                                       
                                        -+++-.   .=+++:  .==. -=-:=+=. .=#%%+:.-=::++=:    .=++=:   -=::=--+%%+=.                                     
                                      =%%**#%%= =%%+=*%*.-%%- #%%#*#%%=:+%%%*-:#%%#+#%%* .#%%**%%#:.#%%%#=-*%%#+:                                     
                                     -%%=   =%%:=%%%*=:  -%%- #%*.  *%*..*%*. :#%+   =%%-*%#:   %%+:*%#.   :%@:                                       
                                     -%%=   =%%. ..-+#%%:-%%- #%+.  *%*..*%#. :#%*   =%%-*%#:   %%+:#%*    :%%:                                       
                                      =%%*+#%%= +%%+=*%%:=%%- #%*.  *%*..+%%*-:#%%#+*%%+ .*%%*+%%#:.#%*    .%%#=.                                     
                                        :===:    .-=+=:  .::. :-:   :-:   :==::#%+:==-.    .-==-.   :-:     .-=-.                                     
                                                                              :#%+                                                                    
"""


def fetch_repos():
    headers = {"Accept": "application/vnd.github+json"}
    all_repos = []
    page = 1

    while True:
        try:
            resp = requests.get(
                API_URL,
                headers=headers,
                params={"per_page": 100, "page": page, "type": "all"},
                timeout=15,
            )
        except requests.RequestException as e:
            print(f"{C_RED}Ошибка сети: {e}{C_RESET}")
            return None

        if resp.status_code == 404:
            print(f"{C_RED}Пользователь '{GITHUB_USER}' не существует или недоступен.{C_RESET}")
            return None
        if resp.status_code != 200:
            print(f"{C_RED}Ошибка GitHub API: {resp.status_code} - {resp.text[:200]}{C_RESET}")
            return None

        data = resp.json()
        if not data:
            break

        all_repos.extend(data)
        if len(data) < 100:
            break
        page += 1

    return all_repos


def print_menu(repos):
    print(f"{C_BLUE}{ART}{C_RESET}")
    print(f"{C_GREEN}Доступные инструменты:{C_RESET}")
    print(f"{C_GREEN}{'-' * 40}{C_RESET}")
    for i, repo in enumerate(repos, 1):
        name = repo.get("name", "?")
        desc = repo.get("description") or "без описания"
        url = repo.get("html_url", "")
        print(f"{C_GREEN}{i:3d}.{C_RESET} {name}")
        print(f"     {C_GRAY}{desc}{C_RESET}")
        print(f"     {C_GRAY}{url}{C_RESET}")
        print()
    print(f"{C_GREEN}{'-' * 40}{C_RESET}")
    print(f"{C_GREEN}Всего: {len(repos)} инструментов{C_RESET}")


def choose_indices(count):
    print(f"{C_GREEN}Введите номера инструментов через запятую (например 1,3,5){C_RESET}")
    print(f"{C_GREEN}'all' — все, 'q' — выход{C_RESET}")
    while True:
        raw = input(f"{C_YELLOW}Ваш выбор: {C_RESET}").strip().lower()
        if raw in ("q", "quit", "exit"):
            return None
        if raw == "all":
            return list(range(count))
        try:
            parts = [p.strip() for p in raw.replace(" ", ",").split(",") if p.strip()]
            indices = []
            for p in parts:
                n = int(p)
                if not (1 <= n <= count):
                    raise ValueError
                indices.append(n - 1)
            if not indices:
                raise ValueError
            return sorted(set(indices))
        except ValueError:
            print(f"{C_RED}Некорректный ввод. Введите числа от 1 до {count}, 'all' или 'q'.{C_RESET}")


def install_deps(repo):
    owner = repo["owner"]["login"]
    name = repo["name"]
    branch = repo.get("default_branch", "main")
    req_url = f"https://raw.githubusercontent.com/{owner}/{name}/{branch}/requirements.txt"

    try:
        r = requests.get(req_url, timeout=15)
        if r.status_code != 200:
            return True
    except requests.RequestException:
        return True

    print(f"{C_CYAN}  [pip] установка зависимостей ...{C_RESET}")
    try:
        subprocess.run(
            [sys.executable, "-m", "pip", "install", "-r", req_url],
            capture_output=True,
            text=True,
            timeout=300,
        )
        return True
    except Exception as e:
        print(f"{C_RED}  [ошибка] pip: {e}{C_RESET}")
        return False


def download_and_run(repo):
    name = repo["name"]
    owner = repo["owner"]["login"]
    branch = repo.get("default_branch", "main")

    print(f"{C_CYAN}  [подготовка] {name} ...{C_RESET}")
    install_deps(repo)

    archive_url = f"https://github.com/{owner}/{name}/archive/refs/heads/{branch}.zip"
    print(f"{C_CYAN}  [скачивание] {name} ...{C_RESET}")

    tmp_dir = tempfile.mkdtemp(prefix=f"gh_{name}_")
    zip_path = os.path.join(tmp_dir, f"{name}.zip")

    try:
        r = requests.get(archive_url, timeout=60, stream=True)
        r.raise_for_status()
        with open(zip_path, "wb") as f:
            for chunk in r.iter_content(chunk_size=8192):
                f.write(chunk)
    except Exception as e:
        print(f"{C_RED}  [ошибка] скачивание: {e}{C_RESET}")
        return False

    try:
        with zipfile.ZipFile(zip_path, "r") as z:
            z.extractall(tmp_dir)
    except Exception as e:
        print(f"{C_RED}  [ошибка] распаковка: {e}{C_RESET}")
        return False

    extracted = [d for d in os.listdir(tmp_dir) if os.path.isdir(os.path.join(tmp_dir, d))]
    if not extracted:
        print(f"{C_RED}  [ошибка] пустой архив{C_RESET}")
        return False

    project_dir = os.path.join(tmp_dir, extracted[0])

    script = None
    for entry in ("main.py", "app.py", "run.py", "__main__.py"):
        p = os.path.join(project_dir, entry)
        if os.path.exists(p):
            script = p
            break

    if not script:
        py_files = [f for f in os.listdir(project_dir) if f.endswith(".py")]
        if py_files:
            script = os.path.join(project_dir, sorted(py_files)[0])

    if not script:
        print(f"{C_YELLOW}  [пропуск] не найден Python-файл для запуска{C_RESET}")
        return False

    print(f"{C_CYAN}  [запуск] {os.path.basename(script)} ...{C_RESET}")
    try:
        subprocess.run([sys.executable, script], cwd=project_dir, check=False)
        return True
    except Exception as e:
        print(f"{C_RED}  [ошибка] запуск: {e}{C_RESET}")
        return False


def main():
    repos = fetch_repos()

    if repos is None:
        print(f"{C_RED}  (не удалось загрузить список инструментов){C_RESET}")
        sys.exit(1)

    if not repos:
        print(f"{C_YELLOW}  (у пользователя нет публичных репозиториев){C_RESET}")
        sys.exit(0)

    print_menu(repos)
    print()

    indices = choose_indices(len(repos))
    if indices is None:
        print(f"{C_YELLOW}Выход.{C_RESET}")
        return

    print(f"\n{C_GREEN}Запуск выбранных инструментов ({len(indices)}):{C_RESET}")
    ok = 0
    for idx in indices:
        repo = repos[idx]
        if download_and_run(repo):
            ok += 1

    print(f"{C_GREEN}{'-' * 40}{C_RESET}")
    print(f"{C_GREEN}Успешно: {ok} из {len(indices)}{C_RESET}")


if __name__ == "__main__":
    main()