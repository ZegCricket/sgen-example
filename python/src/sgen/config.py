import os
from datetime import timedelta
from enum import StrEnum
from pathlib import Path

from pydantic import BaseModel, Field
from pydantic.types import StringConstraints
from typing_extensions import Annotated

from sgen._utils import (
    BonsaiSgenSerializers,
    bonsai_sgen,
    export_schema,
    pascal_to_snake_case,
)


class SessionType(StrEnum):
    TRAINING = "Training"
    STEADY_STATE = "SteadyState"


class Session(BaseModel):
    number: int = Field(description="The number of the current session", gt=0)
    type: SessionType = Field(
        description="The session type.", default=SessionType.STEADY_STATE
    )
    duration: timedelta = Field(description="The session duration.")


class Config(BaseModel):
    animal: str = Field(description="The ID of the animal.")
    batch: str = Field(description="The batch to which the animal belongs to.")
    session: Session = Field(description="Session-related parameters.")
    device_port: Annotated[str, StringConstraints(pattern=r"^COM\d+$")] = Field(
        description="The device serial port."
    )


def main() -> None:
    json_schema = export_schema(Config)
    schema_name = Config.__name__
    _dashed = pascal_to_snake_case(schema_name).replace("_", "-")
    schema_path = Path(rf"../src/config/schemas/{_dashed}-schema.json")
    os.makedirs(schema_path.parent, exist_ok=True)
    with open(schema_path, "w", encoding="utf-8") as f:
        f.write(json_schema)

    bonsai_sgen(
        schema_path=schema_path,
        output_path=Path(rf"../src/Extensions/{schema_name}.cs"),
        namespace=schema_name,
        serializer=[BonsaiSgenSerializers.JSON, BonsaiSgenSerializers.YAML],
    )


if __name__ == "__main__":
    main()
