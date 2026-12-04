'''
Created on Jun 14, 2011
FP-Growth FP means frequent pattern
the FP-Growth algorithm needs: 
1. FP-tree (class treeNode)
2. header table (use dict)

This finds frequent itemsets similar to apriori but does not 
find association rules.  

@author: Peter
'''
class treeNode:
    def __init__(self, nameValue, numOccur, parentNode):
        self.name = nameValue
        self.count = numOccur
        self.nodeLink = None
        self.parent = parentNode      #needs to be updated
        self.children = {} 
    
    def inc(self, numOccur):
        self.count += numOccur
        
    def disp(self, ind=1):
        print('  '*ind, self.name, ' ', self.count)
        for child in self.children.values():
            child.disp(ind+1)

def createTree(dataSet, minSup=1, itemOrder=None): #create FP-tree from dataset but don't mine
    # itemOrder: optional list giving the priority of items with equal counts (earlier = closer to root)
    rank = {item: i for i, item in enumerate(itemOrder or [])}
    headerTable = {}
    #go over dataSet twice
    for trans in dataSet:#first pass counts frequency of occurance
        for item in trans:
            headerTable[item] = headerTable.get(item, 0) + dataSet[trans]
    headerTableCopy = headerTable.copy()
    for k in headerTableCopy.keys():  #remove items not meeting minSup
        if headerTable[k] < minSup: 
            del(headerTable[k])
    freqItemSet = set(headerTable.keys())
    #print 'freqItemSet: ',freqItemSet
    if len(freqItemSet) == 0: return None, None  #if no items meet min support -->get out
    for k in headerTable:
        headerTable[k] = [headerTable[k], None] #reformat headerTable to use Node link 
    #print 'headerTable: ',headerTable
    retTree = treeNode('Null Set', 1, None) #create tree
    for tranSet, count in dataSet.items():  #go through dataset 2nd time
        localD = {}
        for item in tranSet:  #put transaction items in order
            if item in freqItemSet:
                localD[item] = headerTable[item][0]
        if len(localD) > 0:
            # break ties by itemOrder, then by item name, so the tree shape doesn't depend on hash order
            orderedItems = [v[0] for v in sorted(localD.items(),
                            key=lambda p: (p[1], -rank.get(p[0], len(rank)), p[0]), reverse=True)]
            updateTree(orderedItems, retTree, headerTable, count)#populate tree with ordered freq itemset
    return retTree, headerTable #return tree and header table

def updateTree(items, inTree, headerTable, count):
    if items[0] in inTree.children:#check if orderedItems[0] in retTree.children
        inTree.children[items[0]].inc(count) #incrament count
    else:   #add items[0] to inTree.children
        inTree.children[items[0]] = treeNode(items[0], count, inTree)
        if headerTable[items[0]][1] == None: #update header table 
            headerTable[items[0]][1] = inTree.children[items[0]]
        else:
            updateHeader(headerTable[items[0]][1], inTree.children[items[0]])
    if len(items) > 1:#call updateTree() with remaining ordered items
        updateTree(items[1::], inTree.children[items[0]], headerTable, count)
        
def updateHeader(nodeToTest, targetNode):   #this version does not use recursion
    while (nodeToTest.nodeLink != None):    #Do not use recursion to traverse a linked list!
        nodeToTest = nodeToTest.nodeLink
    nodeToTest.nodeLink = targetNode
        
def ascendTree(leafNode, prefixPath): #ascends from leaf node to root
    if leafNode.parent != None:
        prefixPath.append(leafNode.name)
        ascendTree(leafNode.parent, prefixPath)
    
def findPrefixPath(basePat, treeNode): #treeNode comes from header table
    condPats = {}
    while treeNode != None:
        prefixPath = []
        ascendTree(treeNode, prefixPath)
        if len(prefixPath) > 1: 
            condPats[frozenset(prefixPath[1:])] = treeNode.count
        treeNode = treeNode.nodeLink
    return condPats

def mineTree(inTree, headerTable, minSup, preFix, freqItemList):
    bigL = [v[0] for v in sorted(headerTable.items(), key=lambda p: p[0])]#(sort header table)
    for basePat in bigL:  #start from bottom of header table
        newFreqSet = preFix.copy()
        newFreqSet.add(basePat)
        #print 'finalFrequent Item: ',newFreqSet    #append to set
        freqItemList.append(newFreqSet)
        condPattBases = findPrefixPath(basePat, headerTable[basePat][1])
        #print 'condPattBases :',basePat, condPattBases
        #2. construct cond FP-tree from cond. pattern base
        myCondTree, myHead = createTree(condPattBases, minSup)
        #print 'head from conditional tree: ', myHead
        if myHead != None: #3. mine cond. FP-tree
            print('conditional tree for: ',newFreqSet)
            myCondTree.disp(1)            
            mineTree(myCondTree, myHead, minSup, newFreqSet, freqItemList)

def loadSimpDat():
    simpDat = [['r', 'z', 'h', 'j', 'p'],
               ['z', 'y', 'x', 'w', 'v', 'u', 't', 's'],
               ['z'],
               ['r', 'x', 'n', 'o', 's'],
               ['y', 'r', 'x', 'z', 'q', 't', 'p'],
               ['y', 'z', 'x', 'e', 'q', 's', 't', 'm']]
    return simpDat

def createInitSet(dataSet):
    retDict = {}
    for trans in dataSet:
        key = frozenset(trans)
        retDict[key] = retDict.get(key, 0) + 1   # accumulate duplicate transactions
    return retDict

# twitter (python-twitter) is only needed by the optional getLotsOfTweets example
try:
    import twitter
except ImportError:
    twitter = None
from time import sleep
import re

def textParse(bigString):
    urlsRemoved = re.sub('(http:[/][/]|www.)([a-z]|[A-Z]|[0-9]|[/.]|[~])*', '', bigString)    
    listOfTokens = re.split(r'\W+', urlsRemoved)   # \W* would split between every character in Python 3.7+
    return [tok.lower() for tok in listOfTokens if len(tok) > 2]

def getLotsOfTweets(searchStr):
    if twitter is None:
        raise ImportError("getLotsOfTweets requires the 'python-twitter' package "
                          "(pip install python-twitter) and valid Twitter API credentials.")
    CONSUMER_KEY = ''
    CONSUMER_SECRET = ''
    ACCESS_TOKEN_KEY = ''
    ACCESS_TOKEN_SECRET = ''
    api = twitter.Api(consumer_key=CONSUMER_KEY, consumer_secret=CONSUMER_SECRET,
                      access_token_key=ACCESS_TOKEN_KEY, 
                      access_token_secret=ACCESS_TOKEN_SECRET)
    #you can get 1500 results 15 pages * 100 per page
    resultsPages = []
    for i in range(1,15):
        print("fetching page %d" % i)
        searchResults = api.GetSearch(searchStr, per_page=100, page=i)
        resultsPages.append(searchResults)
        sleep(6)
    return resultsPages

def loadOfflineTweets(fileName='offlineTweets.txt', pageSize=100):
    """Offline stand-in for getLotsOfTweets: one post per line, returned as pages of
    objects with a .text attribute, the same shape mineTweets expects."""
    import os
    from types import SimpleNamespace
    with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), fileName), encoding='utf-8') as f:
        tweets = [SimpleNamespace(text=line.strip()) for line in f if line.strip()]
    return [tweets[i:i + pageSize] for i in range(0, len(tweets), pageSize)]

def mineTweets(tweetArr, minSup=5):
    parsedList = []
    for page in tweetArr:
        for tweet in page:
            parsedList.append(textParse(tweet.text))
    initSet = createInitSet(parsedList)
    myFPtree, myHeaderTab = createTree(initSet, minSup)
    myFreqList = []
    mineTree(myFPtree, myHeaderTab, minSup, set([]), myFreqList)
    return myFreqList

def mineKosarak(minSup=100000, fileName='kosarak.dat'):
    """kosarak.dat: ~1M users' click-streams on a Hungarian news portal, one user per line,
    each number is a news story / section the user viewed."""
    import os, io, contextlib
    with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), fileName)) as f:
        parsedDat = [line.split() for line in f]
    initSet = createInitSet(parsedDat)
    myFPtree, myHeaderTab = createTree(initSet, minSup)
    myFreqList = []
    if myHeaderTab is not None:
        with contextlib.redirect_stdout(io.StringIO()):   # hide mineTree's conditional-tree printing
            mineTree(myFPtree, myHeaderTab, minSup, set([]), myFreqList)
    return len(parsedDat), myFreqList, myHeaderTab

minSup = 3
simpDat = loadSimpDat()
initSet = createInitSet(simpDat)
print(initSet)
bookOrder = ['z', 'x', 'y', 's', 'r', 't']
# tie order used in the book (y, s, r, t all occur 3 times), so the tree matches Fig. 12-2
myFPtree, myHeaderTab = createTree(initSet, minSup, itemOrder=bookOrder)
myFPtree.disp()
# conditional pattern base of 't': start from the first 't' node in the header table
condPats = findPrefixPath('t', myHeaderTab['t'][1])
print(condPats)
# frozensets print in arbitrary order; show each path from root to leaf like the book does
print(', '.join('{%s}: %d' % (', '.join(sorted(path, key=bookOrder.index)), cnt)
                for path, cnt in condPats.items()))
myFreqList = []
mineTree(myFPtree, myHeaderTab, minSup, set([]), myFreqList)

# offline stand-in for the Twitter example: getLotsOfTweets('RIMM') no longer works
import io, contextlib
with contextlib.redirect_stdout(io.StringIO()):   # hide mineTree's conditional-tree printing
    tweetFreqList = mineTweets(loadOfflineTweets(), minSup=5)
print('\n%d frequent word sets in offline tweets:' % len(tweetFreqList))
for wordSet in sorted(tweetFreqList, key=lambda s: (-len(s), sorted(s))):
    print(sorted(wordSet))

# kosarak news click-stream: stories (and story sets) viewed by at least 100,000 users
numUsers, kosarakFreqList, kosarakHeader = mineKosarak(100000)
print('\nkosarak: %d users, %d frequent sets with support >= 100000:' % (numUsers, len(kosarakFreqList)))
for itemSet in sorted(kosarakFreqList, key=lambda s: (len(s), sorted(s, key=int))):
    print(sorted(itemSet, key=int))
