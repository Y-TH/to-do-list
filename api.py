from fastapi import APIRouter, HTTPException, status
from pydantic import BaseModel, Field

import db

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


# GET /todos
@router.get("", response_model=list[Todo])
def list_todos():
    return db.get_all_todos()


# GET /todos/{id}
@router.get("/{todo_id}", response_model=Todo)
def read_todo(todo_id: int):
    todo = db.get_todo(todo_id)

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
def add_todo(payload: TodoCreate):
    return db.create_todo(payload.title)


# PATCH /todos/{id}
@router.patch("/{todo_id}", response_model=Todo)
def edit_todo(todo_id: int, payload: TodoUpdate):
    todo = db.update_todo(
        todo_id,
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
def remove_todo(todo_id: int):
    deleted = db.delete_todo(todo_id)

    if not deleted:
        raise HTTPException(
            status_code=404,
            detail="Todo not found"
        )

    return None