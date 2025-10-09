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


    @staticmethod
    def compensate(left, right, ancestor, middle_index, btree, operation="insert"):
        keys = []
        offsets = []
        children = []

        split_index = left.t if operation == "insert" else left.t // 2
        if operation == "delete" and split_index % 2 == 1:
            split_index += 1

        # add items in right order
        keys.extend(left.keys)
        offsets.extend(left.offsets)
        children.extend(left.children)
        keys.append(ancestor.keys[middle_index])
        offsets.append(ancestor.offsets[middle_index])
        keys.extend(right.keys)
        offsets.extend(right.offsets)
        children.extend(right.children)

        # fill left page
        left.keys = keys[:split_index]
        left.offsets = offsets[:split_index]
        left.children = children[:split_index + 1]

        # fill middle index
        ancestor.keys[middle_index] = keys[split_index]
        ancestor.offsets[middle_index] = offsets[split_index]

        # fill right page
        right.keys = keys[split_index + 1:]
        right.offsets = offsets[split_index + 1:]
        right.children = children[split_index + 1:]

        # save modified modes
        BTree.write_node_to_drive(btree, left)
        BTree.write_node_to_drive(btree, right)
        BTree.write_node_to_drive(btree, ancestor)

    def compensation_insert(left, right, node, ancestor_node, middle_index, btree):
        if left is None and right is None:
            return False
        if right is not None:
            if len(right.keys) < right.t:
                BTreeNode.compensate(node, right, ancestor_node, middle_index + 1, btree, operation="insert")
                return True
        if left is not None:
            if len(left.keys) < left.t:
                BTreeNode.compensate(left, node, ancestor_node, middle_index, btree, operation="insert")
                return True
        return False




        
        
        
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

    def traverse(self):
        result = []
        self._traverse_helper(self.root, result)
        return result

    def _traverse_helper(self, node_index, result):
        node = self.read_node_from_drive(node_index)
        i = 0
        while i < len(node.keys):
            if not node.is_leaf:
                self._traverse_helper(node.children[i], result)
            result.append(node.keys[i])
            i += 1
        if not node.is_leaf:
            self._traverse_helper(node.children[i], result)


    def compensate_and_merge(self, node):
        if node == self.root:
            return
        if node.ancestor is None:
            return
        if len(node.keys) <= self.t // 2:
            # print("Compensating/merging...")
            ancestor_node = self.read_node_from_drive(node.ancestor)
            left, right = BTreeNode.get_node_sibling(node, ancestor_node, self)
            middle_index = ancestor_node.children.index(node.index) - 1
            if BTreeNode.compensation_delete(left, right, node, ancestor_node, middle_index, self):
                return
            if left is not None and len(left.keys) + len(node.keys) < self.t:
                middle_index = ancestor_node.children.index(left.index) - 1
                BTreeNode.merge(left, node, ancestor_node, middle_index + 1, self)
            elif right is not None and len(right.keys) + len(node.keys) < self.t:
                middle_index = ancestor_node.children.index(right.index) - 1
                BTreeNode.merge(node, right, ancestor_node, middle_index, self)
            # print("After compensation/merge...")
            # self.display()
            self.compensate_and_merge(ancestor_node)

    def write_node_to_drive(self, node):
        with open(f"tree_structure/{node.index}.txt", "w") as f:
            f.write(str(node.t) + '\n')
            f.write(str(node.ancestor)+ '\n')
            f.write(str(node.is_leaf)+ '\n')
            f.write(str(node.keys)+ '\n')
            f.write(str(node.offsets)+ '\n')
            f.write(str(node.children)+ '\n')
        self.write_operations += 1

    def insert_to_main_file(self, key, value):
        with open(self.main_file_path, 'a') as f:
            offset = f.tell()
            f.write("1: " + str(key) + ": " + str(value) + "\n")
        return offset

    @staticmethod
    def insert_into_node(key, offset, node):
        i = 0
        while i < len(node.keys):
            if key <= node.keys[i]:
                node.keys.insert(i, key)
                node.offsets.insert(i, offset)
                return
            i += 1

        node.keys.insert(i, key)
        node.offsets.insert(i, offset)

