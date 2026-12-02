"""Attach audit events to state-changing API routes."""
import logging
from uuid import UUID

from fastapi import Request
from fastapi.routing import APIRoute
from sqlalchemy.exc import SQLAlchemyError

from app.services.audit import record

logger = logging.getLogger(__name__)


class AuditedRoute(APIRoute):
    def get_route_handler(self):
        handler = super().get_route_handler()

        async def audited(request: Request):
            response = await handler(request)
            session = request.headers.get("X-Session-Id")
            if session and request.method in {"POST", "PUT", "PATCH", "DELETE"}:
                try:
                    await record(UUID(session), self.path.removeprefix("/api/v1"), "api",
                                 str(response.status_code))
                except ValueError:
                    pass
                except (SQLAlchemyError, OSError, TimeoutError):
                    logger.exception("Could not record API audit event")
            return response

        return audited
