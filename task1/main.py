import os
import time
import threading
import random

nodes = []
buffer = {} # items are in the form 'node_id': [(msg_type, value)]

class Node:
    def __init__(self,id):
        buffer[id] = []
        self.id = id
        self.working = True
        self.state = 'follower' # follower, candidate, leader
        self.last_heartbeat = time.time()  # Initialize with current time. GPT suggested using time.time()
        self.wait_to_elect = False
        self.end_time_wait_to_select = 0
        self.start_vote = False
        self.end_time_vote = 0
        self.candidate_supporters = {}
        self.leader_id = None

    def start(self):
        print(f'node {self.id} started')
        threading.Thread(target=self.run, daemon=True).start()

    def run(self):
        while True:
            while buffer[self.id]:
                msg_type, value = buffer[self.id].pop(0)
                if self.working: self.deliver(msg_type,value)

            current_time = time.time()
            # Step1 Check if the heartbeat has timed out. If so, wait 1-3 seconds before entering the election state.
            if self.working and current_time - self.last_heartbeat >= 1.0:
                if not self.wait_to_elect and self.state == 'follower':
                    self.wait_to_elect = True
                    self.end_time_wait_to_select = current_time + random.randint(1,3)
            
            #Step2 Checking whether the election has started:
                """1.Wait for more than 2 seconds before the election begins.
                2.The heartbeat reception time is more than 1 second."""
            if self.working and self.wait_to_elect and current_time >= self.end_time_wait_to_select:
                if self.state == 'follower' and current_time - self.last_heartbeat >= 1.0:
                    self.state = 'candidate'
                    self.broadcast('candidate', self.id)
                    self.wait_to_elect = False
                    print(f'node {self.id} is starting an election')
                    self.candidate_supporters[self.id] = set()
                    # Vote for self directly instead of broadcasting
                    self.candidate_supporters[self.id].add(self.id)
                    self.broadcast('vote', (self.id, self.id))  # broadcast vote to others
                    self.start_vote = True
                    self.end_time_vote = current_time + 2
            
            # Step3 Check which nodes become the leader first
            leader_found = False # GPT recommends introducing leader_found to prevent the node from constantly starting new elections in Step 4 even if there is already a leader (my bug)
            for candi in self.candidate_supporters.keys():
                if len(self.candidate_supporters[candi]) > len(nodes)//2:
                    print(f'node {self.id} detected node {candi} as leader')
                    self.leader_id = candi
                    if self.id == candi:
                        self.state = 'leader'
                        self.broadcast('heartbeat', self.id)
                        self.last_heartbeat = current_time
                    else:
                        self.state = 'follower'
                    self.start_vote = False
                    self.wait_to_elect = False
                    self.candidate_supporters = {}
                    leader_found = True
                    break

            # Step4 Check if the voting period has ended (only if no leader was found)
            if not leader_found and self.working and self.start_vote and current_time >= self.end_time_vote:
                self.start_vote = False
                if self.state == 'candidate':
                    self.state = 'follower'
                self.candidate_supporters = {}

            # Step5 If the node is the leader, send a heartbeat every 0.1 seconds.
            if self.working and self.state == 'leader' and current_time - self.last_heartbeat >= 0.5:
                self.broadcast('heartbeat', self.id)
                self.last_heartbeat = current_time
            
            time.sleep(0.1)

    def broadcast(self, msg_type, value):
        if self.working:
            for node in nodes:
                if node.id != self.id:  # GPT suggested Don't send to self ！！！
                    buffer[node.id].append((msg_type,value))
    
    def crash(self):
        if self.working:
            self.working = False
            buffer[self.id] = []
    
    def recover(self):
        if not self.working:
            buffer[self.id] = []
            self.working = True

    def deliver(self, msg_type, value):
        
        if msg_type == 'heartbeat': # task1:update self.last_heartbeat; task2: change to follower if not leader
            leader_id = value
            current_time = time.time()
            self.last_heartbeat = current_time
            if self.leader_id != leader_id:
                self.leader_id = leader_id
                print(f'node {self.id} got a heartbeat and followed node {leader_id} as leader')
            # Only change to follower if this node is not the leader sending the heartbeat. GPT！！！
            if self.id != leader_id and self.state != 'follower':
                self.state = 'follower'
            self.start_vote = False
            self.wait_to_elect = False
            self.candidate_supporters = {}
        elif msg_type == 'candidate':   # if self is not a leader, then vote for the candidate
            if self.state != 'leader':
                self.broadcast('vote', (self.id, value))
                self.state = 'follower'
                self.start_vote = False
                self.wait_to_elect = False
                self.candidate_supporters = {}
        elif msg_type == 'vote':    # supporter_id votes for candidate_id
            supporter_id, candidate_id = value  
            if self.candidate_supporters.get(candidate_id) is None:
                self.candidate_supporters[candidate_id] = set()
            self.candidate_supporters[candidate_id].add(supporter_id)
                


            

def initialize(N):
    global nodes
    nodes = [Node(i) for i in range(N)]
    for node in nodes:
        node.start()

if __name__ == "__main__":
    os.system('clear')
    N = 8
    initialize(N)
    print('actions: state, crash, recover')
    while True:
        act = input('\t$ ')
        if act == 'crash' : 
            id = int(input('\tid > '))
            if 0<= id and id<N: nodes[id].crash()
        elif act == 'recover' : 
            id = int(input('\tid > '))
            if 0<= id and id<N: nodes[id].recover()
        elif act == 'state':
            for node in nodes:
                status = node.state if node.working else 'crashed'
                print(f'\t\tnode {node.id}: {status}')

