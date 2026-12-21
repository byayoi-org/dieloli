from PySide6.QtWidgets import QTreeWidget,QAbstractItemView,QTreeWidgetItem
from PySide6.QtGui import QFont
from game_type import TreeItem
import cache_control


class StateMachineTree(QTreeWidget):
    """状态机选择对象"""

    def __init__(self):
        """ 初始化状态机选择对象 """
        super(StateMachineTree,self).__init__()
        self.font = QFont()
        self.font.setPointSize(18)
        self.setHeaderLabel("状态机列表")
        self.setSelectionMode(QAbstractItemView.SingleSelection)
        self.setSelectionBehavior(QAbstractItemView.SelectRows)
        species_nodes = {}
        for (species, now_type), machines in cache_control.state_machine_type_data.items():
            if species not in species_nodes:
                species_nodes[species] = QTreeWidgetItem(self, [species])
                species_nodes[species].setExpanded(True)
            now_root = QTreeWidgetItem(species_nodes[species])
            now_root.setText(0,now_type)
            for state_machine in machines:
                state_machine_node = TreeItem(now_root)
                state_machine_node.cid = state_machine
                state_machine_node.setText(0,cache_control.state_machine_data[state_machine])
        self.setFont(self.font)
