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

    @staticmethod
    def get_node_sibling(node, ancestor_node, btree):
        if ancestor_node is None:
            return None, None
        if len(ancestor_node.children) == 1:
            return None, None

        this_index = ancestor_node.children.index(node.index)
        if this_index == 0:
            return None, BTree.read_node_from_drive(btree, ancestor_node.children[this_index + 1])
        elif this_index == len(ancestor_node.children) - 1:
            return BTree.read_node_from_drive(btree, ancestor_node.children[this_index - 1]), None
        else:
            return BTree.read_node_from_drive(btree, ancestor_node.children[this_index - 1]), BTree.read_node_from_drive(btree, ancestor_node.children[this_index + 1])





        
        
        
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

    @staticmethod
    def split(node, btree):
        # check if node has to be divided
        if len(node.keys) <= node.t:
            return

        # Create a new node
        new_node = BTreeNode(node.t, btree.index_for_node, ancestor=node.ancestor, is_leaf=node.is_leaf)
        btree.index_for_node += 1

        # get middle item
        middle_index = len(node.keys) // 2
        middle_key = node.keys[middle_index]
        middle_offset = node.offsets[middle_index]

        # move right items to new node
        new_node.keys = node.keys[middle_index + 1:]
        new_node.offsets = node.offsets[middle_index + 1:]

        # if node is not a leaf, move children to a new node
        if not node.is_leaf:
            new_node.children = node.children[middle_index + 1:]
            for child in new_node.children:
                child_node = btree.read_node_from_drive(child)
                child_node.ancestor = new_node.index
                btree.write_node_to_drive(child_node)

        # cut moved data
        node.keys = node.keys[:middle_index]
        node.offsets = node.offsets[:middle_index]
        if not node.is_leaf:
            node.children = node.children[:middle_index + 1]

        # create new root
        if node.ancestor is None:
            new_root = BTreeNode(node.t, btree.index_for_node, is_leaf=False)
            btree.index_for_node += 1
            new_root.keys = [middle_key]
            new_root.offsets = [middle_offset]
            new_root.children = [node.index, new_node.index]
            node.ancestor = new_root.index
            new_node.ancestor = new_root.index
            btree.root = new_root.index
            btree.write_node_to_drive(new_root)
            btree.write_node_to_drive(node)
            btree.write_node_to_drive(new_node)
            return

        # move middle key to ancestor node
        ancestor = btree.read_node_from_drive(node.ancestor)
        insert_position = 0
        while insert_position < len(ancestor.keys) and ancestor.keys[insert_position] < middle_key:
            insert_position += 1

        ancestor.keys.insert(insert_position, middle_key)
        ancestor.offsets.insert(insert_position, middle_offset)
        ancestor.children.insert(insert_position + 1, new_node.index)

        new_node.ancestor = ancestor.index
        btree.write_node_to_drive(node)
        btree.write_node_to_drive(new_node)
        btree.write_node_to_drive(ancestor)
        BTreeNode.split(ancestor, btree)

    def search(self, k, node_index=None):
        if node_index is None:
            node_index = self.root
        node = self.read_node_from_drive(node_index)
        i = 0
        while i < len(node.keys) and k > node.keys[i]:
            i += 1

        if i < len(node.keys) and node.keys[i] == k:
            return node, "found"

        if node.is_leaf:
            return node, "not found"

        return self.search(k, node.children[i])

    def write_node_to_drive(self, node):
        with open(f"tree_structure/{node.index}.txt", "w") as f:
            f.write(str(node.t) + '\n')
            f.write(str(node.ancestor)+ '\n')
            f.write(str(node.is_leaf)+ '\n')
            f.write(str(node.keys)+ '\n')
            f.write(str(node.offsets)+ '\n')
            f.write(str(node.children)+ '\n')
        self.write_operations += 1

    def read_node_from_drive(self, node_index):
        if node_index is None:
            return None

        self.read_operations += 1
        with open(f"tree_structure/{node_index}.txt", "r") as f:
            t = int(f.readline().strip())
            node = BTreeNode(t, node_index)
            anc = f.readline().strip()
            if anc == "None":
                node.ancestor = None
            else:
                node.ancestor = int(anc)
            node.is_leaf = True if f.readline().strip() == "True" else False
            line = f.readline().strip()
            node.keys = [] if line == "[]" else list(map(int, line.strip()[1:-1].split(',')))
            line = f.readline().strip()
            node.offsets = [] if line == "[]" else list(map(int, line.strip()[1:-1].split(',')))
            line = f.readline().strip()
            node.children = [] if line == "[]" else list(map(int, line.strip()[1:-1].split(',')))
            self.read_operations += 1
            return node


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

