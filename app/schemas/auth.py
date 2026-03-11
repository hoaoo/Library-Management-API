from pydantic import BaseModel


class TokenResponse(BaseModel):
    # Dữ liệu trả về sau khi login thành công
    access_token: str
    token_type: str = "bearer"