import collections

from opera.error import ParseError
from opera.parser.yaml.node import Node

from .base import Base


class MapWrapper(Base):

    def __getitem__(self, key):
        """TODO: Implement this function"""
        return self.data[key]

    def __iter__(self):
        """TODO: Implement this function"""
        return iter(self.data)

    def values(self):
        """TODO: Implement this function"""
        return self.data.values()

    def keys(self):
        """TODO: Implement this function"""
        return self.data.keys()

    def items(self):
        """TODO: Implement this function"""
        return self.data.items()

    def get(self, key, default=None):
        """TODO: Implement this function"""
        return self.data.get(key, default)

    def dig(self, key, *subpath):
        """TODO: Implement this function"""
        value = self.data.get(key)
        if value is None or not subpath:
            return value
        return value.dig(*subpath)

    def merge(self, other):
        """TODO: Implement this function"""
        merged_data = collections.OrderedDict(self.data)
        merged_data.update(other.data)
        return MapWrapper(merged_data, self.loc)

    def visit(self, method, *args, **kwargs):
        """TODO: Implement this function"""
        result_data = collections.OrderedDict()
        for key, value in self.data.items():
            if hasattr(value, 'visit'):
                result_data[key] = value.visit(method, *args, **kwargs)
            else:
                result_data[key] = getattr(value, method)(*args, **kwargs)
        return MapWrapper(result_data, self.loc)


class Map:
    def __init__(self, value_class):
        self.value_class = value_class

    def parse(self, yaml_node):
        if not isinstance(yaml_node.value, dict):
            raise ParseError("Expected map.", yaml_node.loc)

        for k in yaml_node.value:
            if not isinstance(k.value, str):
                cls.abort("Expected string key.", k.loc)

        return MapWrapper(collections.OrderedDict(
            (k.value, self.value_class.parse(v))
            for k, v in yaml_node.value.items()
        ), yaml_node.loc)


class OrderedMap(Map):
    def parse(self, yaml_node):
        if not isinstance(yaml_node.value, list):
            raise ParseError(
                "Expected list of single-key maps.", yaml_node.loc,
            )

        data = collections.OrderedDict()
        for item in yaml_node.value:
            if not isinstance(item.value, dict) or len(item.value) != 1:
                raise ParseError("Expected single-key map.", item.loc)
            (k, v), = item.value.items()
            data[k] = v
        return super().parse(Node(data, yaml_node.loc))
