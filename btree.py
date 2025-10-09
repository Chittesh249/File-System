import os
class BTreeNode:
    def __init__(self, t, index, ancestor=None, is_leaf=True):
        self.t = t  # Max number of keys in one node
        self.index = index
        self.keys = []
        self.offsets = []
        self.children = []
        self.ancestor = ancestor
        self.is_leaf = is_leaf
        
        
        
class BTree:
    def __init__(self, file=None, t=4):
        self.root = 0
        self.t = t
        self.main_file_path = file
        self.index_for_node = 0
        # counters
        self.write_operations = 0
        self.read_operations = 0
        # create first file
        root_node = BTreeNode(t, self.index_for_node, None, True)
        self.index_for_node += 1
        self.write_node_to_drive(root_node)