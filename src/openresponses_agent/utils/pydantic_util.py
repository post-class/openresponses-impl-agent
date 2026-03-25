import json

from pydantic import BaseModel


class PydanticUtil:
    @staticmethod
    def get_json_dict(model: BaseModel, property_name: str):
        json_dict = model.model_dump(mode="json", exclude_none=True)
        return json_dict.get(property_name)

    @staticmethod
    def get_json_str(model: BaseModel, property_name: str) -> str:
        json_dict = PydanticUtil.get_json_dict(model, property_name)
        return json.dumps(json_dict, ensure_ascii=False)
