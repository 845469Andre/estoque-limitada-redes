from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.orm import Session
import jwt

from app.infrastructure.database import get_db
from app.infrastructure.models import UsuarioModel
from app.infrastructure.security import decodificar_token

bearer_scheme = HTTPBearer(auto_error=False)


def get_usuario_atual(
    credentials: HTTPAuthorizationCredentials | None = Depends(bearer_scheme),
    db: Session = Depends(get_db),
) -> UsuarioModel:
    nao_autorizado = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED, detail="Entre novamente para continuar."
    )
    if credentials is None:
        raise nao_autorizado
    try:
        payload = decodificar_token(credentials.credentials)
    except jwt.PyJWTError:
        raise nao_autorizado

    usuario = db.query(UsuarioModel).filter(UsuarioModel.login == payload.get("sub")).first()
    if not usuario:
        raise nao_autorizado
    return usuario
