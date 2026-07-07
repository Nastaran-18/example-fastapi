from fastapi import APIRouter, Depends, HTTPException, Response, status
from sqlalchemy import delete, func, select, update
from sqlalchemy.orm import Session, selectinload
from typing import List, Optional
from .. import models, schemas, oauth2
from ..database import get_db

router = APIRouter(prefix="/posts", tags=["Posts"])


@router.get("/", response_model=list[schemas.PostOut])
def get_posts(db: Session = Depends(get_db),  current_user: models.User = Depends(oauth2.get_current_user),
limit: int = 10, skip: int=0, search: Optional[str]=""):
    stmt = (
        select(models.Post,
               func.count(models.Vote.post_id).label("votes"),
               )
        .join(
            models.Vote,
            models.Vote.post_id == models.Post.id,
            isouter=True        
            )
        .where(models.Post.owner_id == current_user.id) # type: ignore
        .where(models.Post.title.contains(search))
        .group_by(models.Post.id)
        .order_by(models.Post.id)
        .limit(limit)
        .offset(skip)
    )

    
    result = db.execute(stmt).all()

    return [
        {
            "post": row[0],
            "votes": row[1],
        }
        for row in result
    ]


@router.get("/{id}", response_model=schemas.PostOut)
def get_post(id: int, db: Session = Depends(get_db),  current_user: int = Depends(oauth2.get_current_user),
             limit: int = 10, skip: int=0, search: Optional[str]=""):
    stmt = (
        #select(models.Post)
        #.where(models.Post.id == id)
        #.options(selectinload(models.Post.owner))
          select(models.Post,
               func.count(models.Vote.post_id).label("votes"),
               )
        .join(
            models.Vote,
            models.Vote.post_id == models.Post.id,
            isouter=True        
            )
        .where(models.Post.owner_id == current_user.id) # type: ignore
        .where(models.Post.title.contains(search))
        .group_by(models.Post.id)
        .order_by(models.Post.id)
        .limit(limit)
        .offset(skip)
    )
    result = db.execute(stmt)
    post = result.scalar_one_or_none()

    if post is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"post with id: {id} was not found",
        )
    
    if post.owner != current_user.id: # type: ignore
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to perform this action"
        )

    return post


@router.post("/", status_code=status.HTTP_201_CREATED, response_model=schemas.Post)
def create_post(
    post: schemas.PostCreate,
    db: Session = Depends(get_db),
    
    current_user : models.User = Depends(oauth2.get_current_user)
):
    post_data = post.model_dump()
    
    new_post = models.Post(**post_data, owner_id=current_user.id)
    db.add(new_post)
    db.commit()
    db.refresh(new_post)

    return new_post

    


@router.put("/{id}", response_model=schemas.Post)
def update_post(
    id: int, 
    post: schemas.PostCreate, 
    db: Session = Depends(get_db),
    current_user: models.User = Depends(oauth2.get_current_user),  
):
    # Find the existing post
    existing_post = db.scalar(
        select(models.Post).where(models.Post.id==id)
    )

    if existing_post is None:
        raise HTTPException(
            status_code==status.HTTP_404_NOT_FOUND, # type: ignore
            detail=f"Post with id {id} does not exist",
        )
    
    # Check ownership
    if existing_post.owner_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorizeed to perform this action",
        )
    
    # Update the fields
    for key, value in post.model_dump().items():
        setattr(existing_post, key, value)

    db.commit()
    db.refresh(existing_post)

    return existing_post


@router.delete("/{id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_post(
    id: int, 
    db: Session = Depends(get_db),  
    current_user: int = Depends(oauth2.get_current_user)
    ):

    # Find the post
    post = db.scalar(
        select(models.Post).where(models.Post.id==id)
    )

    if post is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Post with id {id} does not exist",
        )
    
    # Check ownership 
    if post.owner != current_user.id: # type: ignore
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to perform this action"
        )
    
    # Delete the post
    db.execute(
        delete(models.Post).where(models.Post.id==id)
    )
    db.commit()

    return Response(status_code=status.HTTP_204_NO_CONTENT)
