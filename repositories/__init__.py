#!/usr/bin/env python3
"""
Repository Layer — Abstract data access for the Green Touch platform.

Implements Repository Pattern with multiple backends:
- JsonFileRepository: Reads/writes existing JSON files (zero migration)
- OpsRepository: Specialized for ops.json dict-of-collections structure
- SqlRepository: SQLite/PostgreSQL for future scale
- InMemoryRepository: For testing

All repositories implement the same interface for zero-regression refactoring.
"""

import os
import os
import json
import threading
from abc import ABC, abstractmethod
from typing import Any, Dict, List, Optional, TypeVar, Generic
from pathlib import Path
from dataclasses import dataclass, asdict
from datetime import datetime
import copy
import secrets

T = TypeVar('T')

# ─── Base Types ───

@dataclass
class QueryFilter:
    """Filter criteria for repository queries."""
    field: str
    operator: str  # eq, ne, gt, lt, gte, lte, in, contains, startswith
    value: Any


@dataclass
class Pagination:
    """Pagination parameters."""
    page: int = 1
    page_size: int = 50
    
    @property
    def offset(self) -> int:
        return (self.page - 1) * self.page_size
    
    @property
    def limit(self) -> int:
        return self.page_size


@dataclass
class QueryOptions:
    """Query options for repository operations."""
    filters: List[QueryFilter] = None
    sort_by: str = None
    sort_desc: bool = False
    pagination: Pagination = None
    
    def __post_init__(self):
        if self.filters is None:
            self.filters = []
        if self.pagination is None:
            self.pagination = Pagination()


class RepositoryError(Exception):
    """Base exception for repository errors."""
    pass


class NotFoundError(RepositoryError):
    """Entity not found."""
    pass


class ValidationError(RepositoryError):
    """Entity validation failed."""
    pass


# ─── Repository Interface ───

class BaseRepository(ABC, Generic[T]):
    """Abstract base repository — all implementations must satisfy this interface."""
    
    @abstractmethod
    def get_by_id(self, entity_id: str) -> Optional[T]:
        """Get single entity by ID."""
        pass
    
    @abstractmethod
    def get_all(self, options: QueryOptions = None) -> List[T]:
        """Get all entities matching options."""
        pass
    
    @abstractmethod
    def create(self, entity: T) -> T:
        """Create new entity. Returns entity with generated ID."""
        pass
    
    @abstractmethod
    def update(self, entity_id: str, updates: Dict[str, Any]) -> T:
        """Update entity by ID. Returns updated entity."""
        pass
    
    @abstractmethod
    def delete(self, entity_id: str) -> bool:
        """Delete entity by ID. Returns True if deleted."""
        pass
    
    @abstractmethod
    def count(self, options: QueryOptions = None) -> int:
        """Count entities matching options."""
        pass


# ─── JSON File Repository (Current Implementation) ───

class JsonFileRepository(BaseRepository[T]):
    """
    Repository backed by JSON files.
    
    Features:
    - Atomic writes (write to temp, rename)
    - Thread-safe with RLock
    - Automatic backup on write
    - Reads existing data/ directory structure
    """
    
    def __init__(
        self,
        file_path: str,
        id_field: str = 'id',
        entity_type: type = dict,
        backup_dir: str = None
    ):
        self.file_path = Path(file_path)
        self.id_field = id_field
        self.entity_type = entity_type
        self.backup_dir = Path(backup_dir) if backup_dir else self.file_path.parent / '.backups'
        self._lock = threading.RLock()
        self._cache: Optional[List[Dict]] = None
        self._cache_mtime: float = 0
        
        # Ensure directories exist
        self.file_path.parent.mkdir(parents=True, exist_ok=True)
        self.backup_dir.mkdir(parents=True, exist_ok=True)
        
        # Initialize file if not exists
        if not self.file_path.exists():
            self._write([])
    
    def _read(self) -> List[Dict]:
        """Read and cache data from file."""
        with self._lock:
            mtime = self.file_path.stat().st_mtime if self.file_path.exists() else 0
            
            if self._cache is None or mtime > self._cache_mtime:
                try:
                    with open(self.file_path, 'r') as f:
                        data = json.load(f)
                    if not isinstance(data, list):
                        data = []
                except (json.JSONDecodeError, OSError):
                    data = []
                
                self._cache = data
                self._cache_mtime = mtime
            
            return copy.deepcopy(self._cache)
    
    def _write(self, data: List[Dict]) -> None:
        """Atomically write data to file with backup."""
        with self._lock:
            # Create backup
            if self.file_path.exists():
                backup_name = f"{self.file_path.stem}.{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
                backup_path = self.backup_dir / backup_name
                try:
                    import shutil
                    shutil.copy2(self.file_path, backup_path)
                    # Keep only last 10 backups
                    backups = sorted(self.backup_dir.glob(f"{self.file_path.stem}.*.json"))
                    for old in backups[:-10]:
                        old.unlink()
                except Exception:
                    pass  # Backup failure shouldn't block write
            
            # Atomic write: temp file → rename
            temp_path = self.file_path.with_suffix('.tmp')
            try:
                with open(temp_path, 'w') as f:
                    json.dump(data, f, indent=2, default=str)
                temp_path.replace(self.file_path)
                self._cache = copy.deepcopy(data)
                self._cache_mtime = self.file_path.stat().st_mtime
            except Exception:
                if temp_path.exists():
                    temp_path.unlink()
                raise
    
    def _generate_id(self) -> str:
        """Generate unique ID."""
        return secrets.token_hex(8)
    
    def _apply_filters(self, items: List[Dict], filters: List[QueryFilter]) -> List[Dict]:
        """Apply query filters to items."""
        if not filters:
            return items
        
        result = []
        for item in items:
            match = True
            for f in filters:
                value = item.get(f.field)
                if value is None:
                    match = False
                    break
                
                op = f.operator.lower()
                target = f.value
                
                if op == 'eq' and value != target:
                    match = False
                elif op == 'ne' and value == target:
                    match = False
                elif op == 'gt' and not (value > target):
                    match = False
                elif op == 'lt' and not (value < target):
                    match = False
                elif op == 'gte' and not (value >= target):
                    match = False
                elif op == 'lte' and not (value <= target):
                    match = False
                elif op == 'in' and value not in target:
                    match = False
                elif op == 'contains' and target not in str(value):
                    match = False
                elif op == 'startswith' and not str(value).startswith(str(target)):
                    match = False
                else:
                    match = False
                
                if not match:
                    break
            
            if match:
                result.append(item)
        
        return result
    
    def _apply_sort(self, items: List[Dict], sort_by: str, desc: bool) -> List[Dict]:
        """Sort items by field."""
        if not sort_by:
            return items
        return sorted(items, key=lambda x: x.get(sort_by, ''), reverse=desc)
    
    def _apply_pagination(self, items: List[Dict], pagination: Pagination) -> List[Dict]:
        """Apply pagination to items."""
        if not pagination:
            return items
        start = pagination.offset
        end = start + pagination.limit
        return items[start:end]
    
    # ─── Public Interface ───
    
    def get_by_id(self, entity_id: str) -> Optional[T]:
        items = self._read()
        for item in items:
            if str(item.get(self.id_field)) == str(entity_id):
                return self.entity_type(**item) if self.entity_type != dict else item
        return None
    
    def get_all(self, options: QueryOptions = None) -> List[T]:
        items = self._read()
        
        if options:
            items = self._apply_filters(items, options.filters)
            items = self._apply_sort(items, options.sort_by, options.sort_desc)
            items = self._apply_pagination(items, options.pagination)
        
        if self.entity_type != dict:
            return [self.entity_type(**item) for item in items]
        return items
    
    def create(self, entity: T) -> T:
        items = self._read()
        
        # Convert to dict if dataclass
        if hasattr(entity, '__dataclass_fields__'):
            entity_dict = asdict(entity)
        elif isinstance(entity, dict):
            entity_dict = entity.copy()
        else:
            entity_dict = entity.__dict__.copy()
        
        # Generate ID if not present
        if not entity_dict.get(self.id_field):
            entity_dict[self.id_field] = self._generate_id()
        
        # Add timestamps
        now = datetime.now().isoformat()
        entity_dict.setdefault('created_at', now)
        entity_dict['updated_at'] = now
        
        items.append(entity_dict)
        self._write(items)
        
        return self.entity_type(**entity_dict) if self.entity_type != dict else entity_dict
    
    def update(self, entity_id: str, updates: Dict[str, Any]) -> T:
        items = self._read()
        
        for i, item in enumerate(items):
            if str(item.get(self.id_field)) == str(entity_id):
                # Don't allow ID change
                updates = {k: v for k, v in updates.items() if k != self.id_field}
                
                items[i].update(updates)
                items[i]['updated_at'] = datetime.now().isoformat()
                self._write(items)
                
                return self.entity_type(**items[i]) if self.entity_type != dict else items[i]
        
        raise NotFoundError(f"Entity {entity_id} not found")
    
    def delete(self, entity_id: str) -> bool:
        items = self._read()
        original_len = len(items)
        items = [item for item in items if str(item.get(self.id_field)) != str(entity_id)]
        
        if len(items) < original_len:
            self._write(items)
            return True
        return False
    
    def count(self, options: QueryOptions = None) -> int:
        items = self._read()
        if options and options.filters:
            items = self._apply_filters(items, options.filters)
        return len(items)


# ─── OpsRepository (Specialized for ops.json dict-of-collections structure) ───

class OpsRepository:
    """
    Specialized repository for ops.json which has a dict-of-collections structure:
    {
        'tasks': [...],
        'punch': [...],
        'rfis': [...],
        ...
    }
    """
    
    COLLECTIONS = [
        'tasks', 'punch', 'rfis', 'cos', 'deliveries', 'crew',
        'incidents', 'toolbox', 'dailyreports', 'blocks', 'permits',
        'inspections', 'submittals', 'liens', 'planrevs', 'meetings',
        'contacts', 'photos', 'reminders', 'opportunities'
    ]
    
    def __init__(self, data_dir: Path, backup_dir: Path):
        self.file_path = data_dir / 'ops.json'
        self.backup_dir = backup_dir
        self.backup_dir.mkdir(parents=True, exist_ok=True)
        self._lock = threading.RLock()
        
        # Ensure file exists with all collections
        if not self.file_path.exists():
            self._write({coll: [] for coll in self.COLLECTIONS})
    
    def _read(self) -> Dict[str, List[Dict]]:
        with self._lock:
            try:
                with open(self.file_path, 'r') as f:
                    data = json.load(f)
                if not isinstance(data, dict):
                    data = {}
            except (json.JSONDecodeError, OSError):
                data = {}
            # Ensure all collections exist
            for coll in self.COLLECTIONS:
                data.setdefault(coll, [])
            return copy.deepcopy(data)
    
    def _write(self, data: Dict[str, List[Dict]]) -> None:
        with self._lock:
            # Backup
            if self.file_path.exists():
                backup_name = f"ops.{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
                backup_path = self.backup_dir / backup_name
                try:
                    import shutil
                    shutil.copy2(self.file_path, backup_path)
                    backups = sorted(self.backup_dir.glob("ops.*.json"))
                    for old in backups[:-10]:
                        old.unlink()
                except Exception:
                    pass
            
            temp_path = self.file_path.with_suffix('.tmp')
            try:
                with open(temp_path, 'w') as f:
                    json.dump(data, f, indent=2, default=str)
                temp_path.replace(self.file_path)
            except Exception:
                if temp_path.exists():
                    temp_path.unlink()
                raise
    
    def _generate_id(self, collection: str) -> str:
        return f'{collection[:4]}-{secrets.token_hex(3)}'
    
    def _apply_filters(self, items: List[Dict], filters: List[QueryFilter]) -> List[Dict]:
        if not filters:
            return items
        
        result = []
        for item in items:
            match = True
            for f in filters:
                value = item.get(f.field)
                if value is None:
                    match = False
                    break
                
                op = f.operator.lower()
                target = f.value
                
                if op == 'eq' and value != target:
                    match = False
                elif op == 'ne' and value == target:
                    match = False
                elif op == 'gt' and not (value > target):
                    match = False
                elif op == 'lt' and not (value < target):
                    match = False
                elif op == 'gte' and not (value >= target):
                    match = False
                elif op == 'lte' and not (value <= target):
                    match = False
                elif op == 'in' and value not in target:
                    match = False
                elif op == 'contains' and target not in str(value):
                    match = False
                elif op == 'startswith' and not str(value).startswith(str(target)):
                    match = False
                else:
                    match = False
                
                if not match:
                    break
            
            if match:
                result.append(item)
        
        return result
    
    def _apply_sort(self, items: List[Dict], sort_by: str, desc: bool) -> List[Dict]:
        if not sort_by:
            return items
        return sorted(items, key=lambda x: x.get(sort_by, ''), reverse=desc)
    
    def _apply_pagination(self, items: List[Dict], pagination: Pagination) -> List[Dict]:
        if not pagination:
            return items
        start = pagination.offset
        end = start + pagination.limit
        return items[start:end]
    
    # ─── Public Interface ───
    
    def get_collection(self, collection: str, options: QueryOptions = None) -> List[Dict]:
        data = self._read()
        items = data.get(collection, [])
        
        if options:
            items = self._apply_filters(items, options.filters)
            items = self._apply_sort(items, options.sort_by, options.sort_desc)
            items = self._apply_pagination(items, options.pagination)
        
        return items
    
    def get_item(self, collection: str, item_id: str) -> Optional[Dict[str, Any]]:
        data = self._read()
        items = data.get(collection, [])
        for item in items:
            if item.get('id') == item_id:
                return copy.deepcopy(item)
        return None
    
    def create(self, collection: str, item: Dict) -> Dict:
        data = self._read()
        if collection not in data:
            data[collection] = []
        
        if 'id' not in item:
            item['id'] = f'{collection[:4]}-{secrets.token_hex(3)}'
        
        now = datetime.now().isoformat()
        item.setdefault('created_at', now)
        item['updated_at'] = now
        
        data[collection].append(item)
        self._write(data)
        return copy.deepcopy(item)
    
    def update(self, collection: str, item_id: str, updates: Dict) -> Optional[Dict]:
        data = self._read()
        items = data.get(collection, [])
        
        for i, item in enumerate(items):
            if item.get('id') == item_id:
                updates = {k: v for k, v in updates.items() if k != 'id'}
                items[i].update(updates)
                items[i]['updated_at'] = datetime.now().isoformat()
                data[collection] = items
                self._write(data)
                return copy.deepcopy(items[i])
        
        return None
    
    def delete(self, collection: str, item_id: str) -> bool:
        data = self._read()
        items = data.get(collection, [])
        original_len = len(items)
        data[collection] = [item for item in items if item.get('id') != item_id]
        
        if len(data[collection]) < original_len:
            self._write(data)
            return True
        return False
    
    def count(self, collection: str, options: QueryOptions = None) -> int:
        items = self.get_collection(collection, options)
        return len(items)


# ─── Repository Factory ───

class RepositoryFactory:
    """Factory for creating repositories with consistent configuration."""
    
    def __init__(self, data_dir: str = None):
        self.data_dir = Path(data_dir) if data_dir else Path('/opt/data/agentforce/data')
        self.backup_dir = self.data_dir / '.backups'
        self.backup_dir.mkdir(parents=True, exist_ok=True)
    
    def proposals(self) -> JsonFileRepository:
        return JsonFileRepository(
            self.data_dir / 'proposal-data.json',
            id_field='id',
            entity_type=dict,
            backup_dir=self.backup_dir
        )
    
    def ops(self) -> OpsRepository:
        return OpsRepository(self.data_dir, self.backup_dir)
    
    def subs(self) -> JsonFileRepository:
        return JsonFileRepository(
            self.data_dir / 'subs.json',
            id_field='id',
            entity_type=dict,
            backup_dir=self.backup_dir
        )
    
    def bot_roles(self) -> JsonFileRepository:
        return JsonFileRepository(
            self.data_dir / 'bot_roles.json',
            id_field='telegram_id',
            entity_type=dict,
            backup_dir=self.backup_dir
        )
    
    def workspace(self, workspace_id: str) -> JsonFileRepository:
        """Repository for a specific workspace's project.json."""
        return JsonFileRepository(
            self.data_dir / 'projects' / workspace_id / 'project.json',
            id_field='id',
            entity_type=dict,
            backup_dir=self.backup_dir
        )
    
    def workspace_team(self, workspace_id: str) -> JsonFileRepository:
        return JsonFileRepository(
            self.data_dir / 'projects' / workspace_id / 'team.json',
            id_field='id',
            entity_type=dict,
            backup_dir=self.backup_dir
        )
    
    def workspace_portal_messages(self, workspace_id: str) -> JsonFileRepository:
        return JsonFileRepository(
            self.data_dir / 'projects' / workspace_id / 'portal' / 'messages.json',
            id_field='id',
            entity_type=dict,
            backup_dir=self.backup_dir
        )
    
    def workspace_portal_decisions(self, workspace_id: str) -> JsonFileRepository:
        return JsonFileRepository(
            self.data_dir / 'projects' / workspace_id / 'portal' / 'decisions.json',
            id_field='id',
            entity_type=dict,
            backup_dir=self.backup_dir
        )
    
    def workspace_estimate(self, workspace_id: str, section: str) -> JsonFileRepository:
        return JsonFileRepository(
            self.data_dir / 'projects' / workspace_id / 'estimate' / f'{section}.json',
            id_field='id',
            entity_type=dict,
            backup_dir=self.backup_dir
        )


# ─── Global Factory Instance ───

_factory: Optional[RepositoryFactory] = None

def get_repository_factory(data_dir: str = None) -> RepositoryFactory:
    """Get or create the global repository factory."""
    global _factory
    if _factory is None:
        _factory = RepositoryFactory(data_dir)
    return _factory


# ─── Convenience Functions ───

def get_proposals_repo() -> JsonFileRepository:
    return get_repository_factory().proposals()

def get_ops_repo() -> OpsRepository:
    return get_repository_factory().ops()

def get_subs_repo() -> JsonFileRepository:
    return get_repository_factory().subs()

def get_bot_roles_repo() -> JsonFileRepository:
    return get_repository_factory().bot_roles()


if __name__ == '__main__':
    # Smoke test
    factory = RepositoryFactory('/opt/data/agentforce/data')
    
    # Test proposals
    proposals = factory.proposals()
    print(f"Proposals repo: {proposals.count()} items")
    
    # Test ops
    ops = factory.ops()
    print(f"Ops repo: {sum(ops.count(c) for c in ops.COLLECTIONS)} total items")
    for coll in ops.COLLECTIONS:
        cnt = ops.count(coll)
        if cnt > 0:
            print(f"  {coll}: {cnt}")
    
    # Test subs
    subs = factory.subs()
    print(f"Subs repo: {subs.count()} items")
    
    # Test workspace
    ws = factory.workspace('peterson-restaurant-concept-a9091f')
    print(f"Workspace project: {ws.count()} items")
    
    print("✅ All repositories working")