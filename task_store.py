import json
import os
import uuid
import tempfile
from datetime import date, datetime, timedelta


class TaskStore:
    def __init__(self, filepath=None):
        if filepath is None:
            base_dir = os.path.dirname(os.path.abspath(__file__))
            filepath = os.path.join(base_dir, "data", "tasks.json")
        self.filepath = filepath
        self._ensure_dir()
        self.data = self._load()

    def _ensure_dir(self):
        os.makedirs(os.path.dirname(self.filepath), exist_ok=True)

    def _load(self):
        if not os.path.exists(self.filepath):
            return {"tasks": []}
        try:
            with open(self.filepath, "r", encoding="utf-8") as f:
                data = json.load(f)
                if "tasks" not in data or not isinstance(data["tasks"], list):
                    return {"tasks": []}
                return data
        except (json.JSONDecodeError, IOError):
            return {"tasks": []}

    def _save(self):
        dir_name = os.path.dirname(self.filepath)
        fd, tmp_path = tempfile.mkstemp(dir=dir_name, suffix=".tmp")
        try:
            with os.fdopen(fd, "w", encoding="utf-8") as f:
                json.dump(self.data, f, ensure_ascii=False, indent=2)
            os.replace(tmp_path, self.filepath)
        except:
            os.unlink(tmp_path)
            raise

    def add_task(self, text, category, due_date=None):
        task = {
            "id": str(uuid.uuid4()),
            "text": text,
            "category": category,
            "completed": False,
            "created_at": datetime.now().isoformat(timespec="seconds"),
            "completed_at": None,
            "due_date": due_date,
        }
        self.data["tasks"].append(task)
        self._save()
        return task

    def delete_task(self, task_id):
        for i, task in enumerate(self.data["tasks"]):
            if task["id"] == task_id:
                self.data["tasks"].pop(i)
                self._save()
                return True
        return False

    def complete_task(self, task_id, completed=True):
        for task in self.data["tasks"]:
            if task["id"] == task_id:
                task["completed"] = completed
                task["completed_at"] = (
                    datetime.now().isoformat(timespec="seconds") if completed else None
                )
                self._save()
                return True
        return False

    def get_tasks(self, category=None, due_date=None):
        tasks = list(self.data["tasks"])
        if category is not None:
            tasks = [t for t in tasks if t.get("category") == category]
        if due_date is not None:
            tasks = [t for t in tasks if t.get("due_date") == due_date]
        tasks.sort(key=self._task_sort_key)
        return tasks

    def get_tasks_for_date(self, date_str):
        tasks = [t for t in self.data["tasks"] if t.get("due_date") == date_str]
        tasks.sort(key=self._task_sort_key)
        return tasks

    def get_upcoming_week_tasks(self):
        today = date.today()
        end_date = today + timedelta(days=6)
        tasks = []
        for task in self.data["tasks"]:
            due = self._parse_date(task.get("due_date"))
            if due is None or due < today or due > end_date:
                continue
            if task.get("completed") and not self._completed_within(task, hours=24):
                continue
            tasks.append(task)
        tasks.sort(
            key=lambda t: (
                self._parse_date(t.get("due_date")) or date.max,
                bool(t.get("completed")),
                t.get("created_at", ""),
            )
        )
        return tasks

    def get_long_term_tasks(self):
        tasks = [t for t in self.data["tasks"] if not t.get("due_date")]
        tasks.sort(key=self._task_sort_key)
        return tasks

    def get_dates_with_tasks(self):
        dates = set()
        for task in self.data["tasks"]:
            d = task.get("due_date")
            if d:
                dates.add(d)
        return sorted(dates)

    def update_task(self, task_id, **kwargs):
        for task in self.data["tasks"]:
            if task["id"] == task_id:
                for key, value in kwargs.items():
                    if key in ("text", "due_date", "category"):
                        task[key] = value
                self._save()
                return True
        return False

    def _task_sort_key(self, task):
        return (
            bool(task.get("completed")),
            self._parse_date(task.get("due_date")) or date.max,
            task.get("created_at", ""),
        )

    def _completed_within(self, task, hours):
        completed_at = self._parse_datetime(task.get("completed_at"))
        if completed_at is None:
            return False
        return datetime.now() - completed_at < timedelta(hours=hours)

    def _parse_date(self, value):
        if not value:
            return None
        try:
            return date.fromisoformat(value)
        except ValueError:
            return None

    def _parse_datetime(self, value):
        if not value:
            return None
        try:
            return datetime.fromisoformat(value)
        except ValueError:
            return None
