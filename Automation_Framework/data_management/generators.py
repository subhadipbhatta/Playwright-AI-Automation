
from faker import Faker

class DataGenerator:
    def __init__(self):
        self.faker = Faker()

    def generate(self, schema):
        """
        schema: dict with 'fields': [{name, type}]
        Example: {"fields": [{"name": "first_name", "type": "first_name"}, ...]}
        """
        record = {}
        for field in schema.get("fields", []):
            name = field["name"]
            ftype = field.get("type", "text")
            if hasattr(self.faker, ftype):
                record[name] = getattr(self.faker, ftype)()
            else:
                record[name] = self.faker.word()
        return record
