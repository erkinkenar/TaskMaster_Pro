import uuid
from typing import Any

from fastapi import APIRouter, HTTPException, status
from fastapi_pagination import Page
from fastapi_pagination.ext.sqlmodel import paginate
from sqlmodel import select

from app.crud.task import task as crud_task
from app.dependencies.deps import ActiveUser, SessionDep
from app.models.task import Task
from app.schemas.task import TaskCreate, TaskResponse, TaskUpdate

router = APIRouter()

@router.post("/", response_model=TaskResponse, status_code=status.HTTP_201_CREATED)
async def create_task(
    session: SessionDep, current_user: ActiveUser, task_in: TaskCreate
) -> Any:
    """
    Yeni bir görev oluşturur. Görevin sahibini (owner_id) 
    giriş yapmış olan kullanıcının ID'sinden otomatik olarak alır.
    """
    return await crud_task.create_with_owner(
        db=session, obj_in=task_in, owner_id=current_user.id
    )

@router.get("/", response_model=Page[TaskResponse])
async def read_tasks(session: SessionDep, current_user: ActiveUser) -> Any:
    """
    Giriş yapmış kullanıcının sadece KENDİ görevlerini sayfalanmış olarak listeler.
    """
    query = select(Task).where(Task.owner_id == current_user.id)
    return await paginate(session, query)

@router.get("/{task_id}", response_model=TaskResponse)
async def read_task(
    session: SessionDep, current_user: ActiveUser, task_id: uuid.UUID
) -> Any:
    """Belirli bir görevin detaylarını getirir."""
    task = await crud_task.get(db=session, id=task_id)
    
    if not task:
        raise HTTPException(status_code=404, detail="Görev bulunamadı.")
    # Güvenlik Kontrolü: Bu görev bu kullanıcıya mı ait?
    if task.owner_id != current_user.id:
        raise HTTPException(status_code=403, detail="Bu görevi görme yetkiniz yok.")
        
    return task

@router.put("/{task_id}", response_model=TaskResponse)
async def update_task(
    session: SessionDep, current_user: ActiveUser, task_id: uuid.UUID, task_in: TaskUpdate
) -> Any:
    """Kullanıcının kendi görevini günceller."""
    task = await crud_task.get(db=session, id=task_id)
    
    if not task:
        raise HTTPException(status_code=404, detail="Görev bulunamadı.")
    if task.owner_id != current_user.id:
        raise HTTPException(status_code=403, detail="Bu görevi güncelleme yetkiniz yok.")
        
    return await crud_task.update(db=session, db_obj=task, obj_in=task_in)

@router.delete("/{task_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_task(
    session: SessionDep, current_user: ActiveUser, task_id: uuid.UUID
) -> None:
    """Kullanıcının kendi görevini tamamen siler."""
    task = await crud_task.get(db=session, id=task_id)
    
    if not task:
        raise HTTPException(status_code=404, detail="Görev bulunamadı.")
    if task.owner_id != current_user.id:
        raise HTTPException(status_code=403, detail="Bu görevi silme yetkiniz yok.")
        
    await crud_task.remove(db=session, id=task_id)