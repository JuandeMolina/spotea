from datetime import datetime

from sqlalchemy import Column, DateTime, ForeignKey, Integer, UniqueConstraint
from sqlalchemy.orm import relationship

from . import Base


class Membership(Base):
    __tablename__ = 'memberships'
    __table_args__ = (
        UniqueConstraint('user_id', 'group_id', name='uq_membership_user_group'),
    )

    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey('users.id'), nullable=False)
    group_id = Column(Integer, ForeignKey('groups.id'), nullable=False)
    joined_at = Column(DateTime, default=datetime.utcnow, nullable=False)

    user = relationship('User', back_populates='memberships')
    group = relationship('Group', back_populates='memberships')

    def to_dict(self):
        return {
            'id': self.id,
            'user_id': self.user_id,
            'group_id': self.group_id,
            'joined_at': self.joined_at.isoformat(),
        }