from typing import List

from src.API_class import HeadHunterAPI
from src.save_json import JSONSaver
from src.vacancy import Vacancy


def print_vacancies(vacancies: List[Vacancy]) -> None:
    if not vacancies:
        print("Вакансий не найдено.")
        return
    for i, v in enumerate(vacancies, start=1):
        avg = v.salary_average()
        salary_str = "не указана" if avg == 0 else f"{int(avg)} {v.currency}"
        print(f"[{i}] {v.title} | {v.employer} | {salary_str}\n  {v.url}")


def user_interaction() -> None:
    api: HeadHunterAPI = HeadHunterAPI(per_page=20)
    saver: JSONSaver = JSONSaver()

    menu: str = """
    Выберите действие:
    1) Поиск вакансий на hh.ru и сохранение в файл
    2) Показать топ N вакансий по зарплате (из файла)
    3) Показать вакансии по ключевому слову (из файла)
    4) Удалить вакансию (по ссылке или полному названию)
    5) Вывести все вакансии (из файла)
    0) Выход
    """
    while True:
        print(menu)
        cmd: str = input("Введите номер команды: ").strip()
        if cmd == "0":
            print("Выход.")
            break
        if cmd == "1":
            query: str = input("Введите поисковый запрос (напр. Python developer): ").strip()
            pages: str = (
                input(
                    "Сколько страниц (по 20 вакансий) загрузить? [по умолчанию 1]: "
                ).strip()
                or "1"
            )
            try:
                pages_i = int(pages)
            except ValueError:
                pages_i = 1
            items: List[dict] = api.get_vacancies(query, pages=pages_i)
            objects: List[Vacancy] = Vacancy.cast_to_object_list(items)
            if not objects:
                print("Не удалось загрузить вакансии или по запросу ничего не найдено.")
            else:
                saver.add_vacancies(objects)
                print(f"Сохранено {len(objects)} вакансий в {saver.filename}")

        elif cmd == "2":
            n = input("Введите N (сколько вакансий показать): ").strip()
            try:
                n_i = int(n)
            except ValueError:
                n_i = 5
            top: List[Vacancy] = saver.get_vacancies(top_n=n_i)
            print_vacancies(top)

        elif cmd == "3":
            kw: str = input("Введите ключевое слово для поиска: ").strip()
            res: List[Vacancy] = saver.get_vacancies(keyword=kw)
            print_vacancies(res)

        elif cmd == "4":
            ident: str = input(
                "Введите ссылку на вакансию или точное название для удаления: "
            ).strip()
            ok: bool = saver.delete_vacancy(ident)
            print("Удалено." if ok else "Вакансия не найдена.")

        elif cmd == "5":
            all_v: List[Vacancy] = saver.get_vacancies()
            print_vacancies(all_v)

        else:
            print("Неверная команда. Попробуйте еще раз.")
