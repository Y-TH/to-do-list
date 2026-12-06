from fastapi import APIRouter, Depends, HTTPException, Query, status
from pydantic import BaseModel, Field

import db
from auth import CurrentUser, get_current_user

router = APIRouter(
    prefix="/todos",
    tags=["Todos"]
)


class TodoCreate(BaseModel):
    title: str = Field(
        min_length=1,
        max_length=200,
        examples=["Apprendre Python"]
    )


class TodoUpdate(BaseModel):
    title: str | None = Field(
        default=None,
        min_length=1,
        max_length=200
    )
    completed: bool | None = None


class Todo(BaseModel):
    id: int
    title: str
    completed: bool
    user_id: str


# GET /todos
@router.get("", response_model=list[Todo])
def list_todos(
    all: bool = Query(
        default=False,
        description="Admins only: list every user's todos instead of just yours."
    ),
    current_user: CurrentUser = Depends(get_current_user),
):
    # un non-admin qui passe all=true est juste ignoré, pas rejeté
    include_all = all and current_user.is_admin
    return db.get_all_todos(current_user.id, include_all=include_all)


# GET /todos/{id}
@router.get("/{todo_id}", response_model=Todo)
def read_todo(
    todo_id: int,
    current_user: CurrentUser = Depends(get_current_user),
):
    todo = db.get_todo(todo_id, current_user.id, is_admin=current_user.is_admin)

    if todo is None:
        raise HTTPException(
            status_code=404,
            detail="Todo not found"
        )

    return todo


# POST /todos
@router.post(
    "",
    response_model=Todo,
    status_code=status.HTTP_201_CREATED
)
def add_todo(
    payload: TodoCreate,
    current_user: CurrentUser = Depends(get_current_user),
):
    return db.create_todo(payload.title, current_user.id)


# PATCH /todos/{id}
@router.patch("/{todo_id}", response_model=Todo)
def edit_todo(
    todo_id: int,
    payload: TodoUpdate,
    current_user: CurrentUser = Depends(get_current_user),
):
    todo = db.update_todo(
        todo_id,
        current_user.id,
        is_admin=current_user.is_admin,
        title=payload.title,
        completed=payload.completed
    )

    if todo is None:
        raise HTTPException(
            status_code=404,
            detail="Todo not found"
        )

    return todo


# DELETE /todos/{id}
@router.delete(
    "/{todo_id}",
    status_code=status.HTTP_204_NO_CONTENT
)
def remove_todo(
    todo_id: int,
    current_user: CurrentUser = Depends(get_current_user),
):
    deleted = db.delete_todo(
        todo_id, current_user.id, is_admin=current_user.is_admin
    )

    if not deleted:
        raise HTTPException(
            status_code=404,
            detail="Todo not found"
        )

    return None
