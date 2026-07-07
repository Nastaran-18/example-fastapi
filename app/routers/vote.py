from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select, delete
from sqlalchemy.orm import Session

from app import database, models, oauth2, schemas

router = APIRouter(
    prefix="/vote",
    tags=["Vote"],
)


@router.post("/", status_code=status.HTTP_201_CREATED)
def vote(
    vote: schemas.Vote,
    db: Session = Depends(database.get_db),
    current_user: models.User = Depends(oauth2.get_current_user),
):
    post = db.scalar(
       select(models.Post).where(models.Post.id == vote.post_id)
    )
    if not post:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, 
                            detail=f"Post with id: {vote.post_id} does not exist")
    # Check if the vote already exists
    existing_vote = db.scalar(
        select(models.Vote).where(
            models.Vote.post_id == vote.post_id,
            models.Vote.user_id == current_user.id,
        )
    )

    if vote.dir == 1:
        if existing_vote:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail=f"User {current_user.id} has already voted on post {vote.post_id}",
            )

        new_vote = models.Vote(
            post_id=vote.post_id,
            user_id=current_user.id,
        )

        db.add(new_vote)
        db.commit()

        return {"message": "Successfully added vote"}

    else:
        if existing_vote is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Vote does not exist",
            )

        db.execute(
            delete(models.Vote).where(
                models.Vote.post_id == vote.post_id,
                models.Vote.user_id == current_user.id,
            )
        )

        db.commit()

        return {"message": "Successfully deleted vote"}