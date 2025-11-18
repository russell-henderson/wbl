"""
Rule implementations and registry for WBL Studio.

This module provides:
- Base TransformRule class (imported from models)
- Concrete rule implementations (CityNameRenameRule, PersonNameRenameRule, etc.)
- Rule registry for looking up rules by name
"""

import random
from pathlib import Path
from typing import Optional

from wbl_core.models import FileItem, ProposedChange, TransformRule


# Rule registry: maps rule names to rule instances
_rule_registry: dict[str, TransformRule] = {}


def register_rule(rule: TransformRule) -> None:
    """
    Register a rule in the global registry.

    Args:
        rule: The TransformRule instance to register
    """
    _rule_registry[rule.name] = rule


def get_rule(rule_name: str) -> Optional[TransformRule]:
    """
    Look up a rule by name in the registry.

    Args:
        rule_name: Name of the rule to retrieve

    Returns:
        TransformRule instance if found, None otherwise
    """
    return _rule_registry.get(rule_name)


def list_rules() -> list[str]:
    """
    Get a list of all registered rule names.

    Returns:
        List of rule names
    """
    return list(_rule_registry.keys())


def load_name_list(data_file: str) -> list[str]:
    """
    Load a list of names from a data file.

    Reads names from a text file, one per line, stripping whitespace
    and skipping empty lines.

    Args:
        data_file: Path to the data file

    Returns:
        List of names from the file

    Raises:
        FileNotFoundError: If the data file cannot be found
        IOError: If the data file cannot be read
    """
    file_path = Path(data_file)
    
    # Try relative to project root, then absolute
    if not file_path.is_absolute():
        # Try data/ directory relative to project root
        project_root = Path(__file__).parent.parent.parent
        data_path = project_root / "data" / file_path.name
        if data_path.exists():
            file_path = data_path
        elif file_path.exists():
            pass  # Use as-is
        else:
            raise FileNotFoundError(f"Data file not found: {data_file}")
    
    if not file_path.exists():
        raise FileNotFoundError(f"Data file not found: {data_file}")
    
    names: list[str] = []
    try:
        with open(file_path, "r", encoding="utf-8") as f:
            for line in f:
                name = line.strip()
                if name:  # Skip empty lines
                    names.append(name)
    except IOError as e:
        raise IOError(f"Failed to read data file {data_file}: {e}")
    
    return names


class CityNameRenameRule(TransformRule):
    """
    Rename files using city names from a predefined list.

    Mirrors the behavior of mass.ps1 but uses the domain model.
    Files are renamed sequentially using city names from data/city_names.txt.
    """

    name = "city_name_rename"
    description = "Rename files using city names from a predefined list"

    def __init__(self, data_file: str = "data/city_names.txt", shuffle: bool = True):
        """
        Initialize city name rename rule.

        Args:
            data_file: Path to the city names data file
            shuffle: If True, shuffle the name list before use (default: True)
        """
        self.data_file = data_file
        self.city_names = load_name_list(data_file)
        if shuffle:
            random.shuffle(self.city_names)
        self.counter = 0

    def apply(self, item: FileItem) -> Optional[ProposedChange]:
        """
        Apply city name renaming rule to a file item.

        Assigns city names sequentially, preserving the file extension.

        Args:
            item: The FileItem to evaluate

        Returns:
            ProposedChange with new name using city name, or None if names exhausted
        """
        if self.counter >= len(self.city_names):
            # No more names available
            return None
        
        city_name = self.city_names[self.counter]
        self.counter += 1
        
        # Preserve extension
        new_name = f"{city_name}{item.extension}"
        new_path = str(Path(item.directory) / new_name)
        
        return ProposedChange(
            original_path=item.full_path,
            proposed_path=new_path,
            reason=self.name,
        )


class PersonNameRenameRule(TransformRule):
    """
    Rename files using person names from a predefined list.

    Mirrors the behavior of RenameFiles.ps1 but uses the domain model.
    Files are renamed sequentially using person names from data/person_names.txt.
    """

    name = "person_name_rename"
    description = "Rename files using person names from a predefined list"

    def __init__(self, data_file: str = "data/person_names.txt", shuffle: bool = True):
        """
        Initialize person name rename rule.

        Args:
            data_file: Path to the person names data file
            shuffle: If True, shuffle the name list before use (default: True)
        """
        self.data_file = data_file
        self.person_names = load_name_list(data_file)
        if shuffle:
            random.shuffle(self.person_names)
        self.counter = 0

    def apply(self, item: FileItem) -> Optional[ProposedChange]:
        """
        Apply person name renaming rule to a file item.

        Assigns person names sequentially, preserving the file extension.

        Args:
            item: The FileItem to evaluate

        Returns:
            ProposedChange with new name using person name, or None if names exhausted
        """
        if self.counter >= len(self.person_names):
            # No more names available
            return None
        
        person_name = self.person_names[self.counter]
        self.counter += 1
        
        # Preserve extension
        new_name = f"{person_name}{item.extension}"
        new_path = str(Path(item.directory) / new_name)
        
        return ProposedChange(
            original_path=item.full_path,
            proposed_path=new_path,
            reason=self.name,
        )


class PatternRenameRule(TransformRule):
    """
    Rename files using a pattern (e.g., '<prefix>_<counter>').

    Supports configurable prefix and starting counter value.
    """

    name = "pattern_rename"
    description = "Rename files using a pattern with prefix and counter"

    def __init__(self, prefix: str = "file", start_counter: int = 1):
        """
        Initialize pattern rename rule.

        Args:
            prefix: Prefix to use in the pattern
            start_counter: Starting counter value
        """
        self.prefix = prefix
        self.start_counter = start_counter
        self.counter = start_counter

    def apply(self, item: FileItem) -> Optional[ProposedChange]:
        """
        Apply pattern renaming rule to a file item.

        Generates names like {prefix}_{counter}{extension}.

        Args:
            item: The FileItem to evaluate

        Returns:
            ProposedChange with new name using pattern, preserving extension
        """
        # Generate new name using prefix and counter
        new_name = f"{self.prefix}_{self.counter}{item.extension}"
        new_path = str(Path(item.directory) / new_name)
        
        # Increment counter for next call
        self.counter += 1
        
        return ProposedChange(
            original_path=item.full_path,
            proposed_path=new_path,
            reason=self.name,
        )


class ByExtensionFolderRule(TransformRule):
    """
    Move files into subfolders organized by extension.

    For example, moves .jpg files into a 'jpg/' subfolder.
    """

    name = "by_extension_folder"
    description = "Move files into subfolders organized by extension"

    def apply(self, item: FileItem) -> Optional[ProposedChange]:
        """
        Apply extension-based folder organization rule to a file item.

        Args:
            item: The FileItem to evaluate

        Returns:
            ProposedChange if applicable, None otherwise
        """
        # TODO: Implement extension-based folder organization logic
        # - Determine target folder based on extension
        # - Return ProposedChange with new path
        raise NotImplementedError("ByExtensionFolderRule.apply() not yet implemented")

