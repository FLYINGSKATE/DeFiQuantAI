// SPDX-License-Identifier: MIT
pragma solidity ^0.8.19;

import "@openzeppelin/contracts/token/ERC20/IERC20.sol";
import "@openzeppelin/contracts/security/ReentrancyGuard.sol";
import "@openzeppelin/contracts/access/Ownable.sol";
import "@openzeppelin/contracts/security/Pausable.sol";

contract StrategyStaking is ReentrancyGuard, Ownable, Pausable {
    IERC20 public stakingToken;
    
    struct Strategy {
        string name;
        string description;
        address manager;
        uint256 totalStaked;
        uint256 performanceFee; // Basis points (100 = 1%)
        bool active;
        uint256 createdAt;
    }
    
    struct Stake {
        uint256 amount;
        uint256 timestamp;
        uint256 strategyId;
        uint256 lastRewardClaim;
    }
    
    struct StrategyResult {
        int256 profitLoss; // Can be negative
        uint256 timestamp;
        uint256 totalValue;
    }
    
    mapping(uint256 => Strategy) public strategies;
    mapping(address => mapping(uint256 => Stake)) public userStakes;
    mapping(uint256 => StrategyResult[]) public strategyResults;
    mapping(address => uint256[]) public userStrategyIds;
    
    uint256 public nextStrategyId = 1;
    uint256 public constant MAX_PERFORMANCE_FEE = 2000; // 20%
    uint256 public constant MIN_STAKE_AMOUNT = 1e18; // 1 token
    
    event StrategyCreated(uint256 indexed strategyId, string name, address indexed manager);
    event Staked(address indexed user, uint256 indexed strategyId, uint256 amount);
    event Unstaked(address indexed user, uint256 indexed strategyId, uint256 amount);
    event StrategyExecuted(uint256 indexed strategyId, int256 profitLoss, uint256 totalValue);
    event RewardsClaimed(address indexed user, uint256 indexed strategyId, uint256 amount);
    
    constructor(address _stakingToken) {
        stakingToken = IERC20(_stakingToken);
    }
    
    function createStrategy(
        string memory _name,
        string memory _description,
        uint256 _performanceFee
    ) external returns (uint256) {
        require(_performanceFee <= MAX_PERFORMANCE_FEE, "Performance fee too high");
        require(bytes(_name).length > 0, "Strategy name required");
        
        uint256 strategyId = nextStrategyId++;
        
        strategies[strategyId] = Strategy({
            name: _name,
            description: _description,
            manager: msg.sender,
            totalStaked: 0,
            performanceFee: _performanceFee,
            active: true,
            createdAt: block.timestamp
        });
        
        emit StrategyCreated(strategyId, _name, msg.sender);
        return strategyId;
    }
    
    function stakeTokens(uint256 _strategyId, uint256 _amount) 
        external 
        nonReentrant 
        whenNotPaused 
    {
        require(_amount >= MIN_STAKE_AMOUNT, "Amount too small");
        require(strategies[_strategyId].active, "Strategy not active");
        require(stakingToken.transferFrom(msg.sender, address(this), _amount), "Transfer failed");
        
        Stake storage userStake = userStakes[msg.sender][_strategyId];
        
        if (userStake.amount == 0) {
            userStrategyIds[msg.sender].push(_strategyId);
            userStake.strategyId = _strategyId;
            userStake.timestamp = block.timestamp;
            userStake.lastRewardClaim = block.timestamp;
        }
        
        userStake.amount += _amount;
        strategies[_strategyId].totalStaked += _amount;
        
        emit Staked(msg.sender, _strategyId, _amount);
    }
    
    function unstakeTokens(uint256 _strategyId, uint256 _amount) 
        external 
        nonReentrant 
    {
        Stake storage userStake = userStakes[msg.sender][_strategyId];
        require(userStake.amount >= _amount, "Insufficient staked amount");
        
        userStake.amount -= _amount;
        strategies[_strategyId].totalStaked -= _amount;
        
        require(stakingToken.transfer(msg.sender, _amount), "Transfer failed");
        
        emit Unstaked(msg.sender, _strategyId, _amount);
    }
    
    function recordStrategyResult(
        uint256 _strategyId,
        int256 _profitLoss,
        uint256 _totalValue
    ) external {
        require(strategies[_strategyId].manager == msg.sender, "Only strategy manager");
        require(strategies[_strategyId].active, "Strategy not active");
        
        strategyResults[_strategyId].push(StrategyResult({
            profitLoss: _profitLoss,
            timestamp: block.timestamp,
            totalValue: _totalValue
        }));
        
        emit StrategyExecuted(_strategyId, _profitLoss, _totalValue);
    }
    
    function calculateUserRewards(address _user, uint256 _strategyId) 
        public 
        view 
        returns (uint256) 
    {
        Stake memory userStake = userStakes[_user][_strategyId];
        if (userStake.amount == 0) return 0;
        
        Strategy memory strategy = strategies[_strategyId];
        StrategyResult[] memory results = strategyResults[_strategyId];
        
        uint256 totalRewards = 0;
        uint256 userShare = (userStake.amount * 1e18) / strategy.totalStaked;
        
        for (uint i = 0; i < results.length; i++) {
            if (results[i].timestamp > userStake.lastRewardClaim && results[i].profitLoss > 0) {
                uint256 profit = uint256(results[i].profitLoss);
                uint256 userProfit = (profit * userShare) / 1e18;
                
                // Subtract performance fee
                uint256 fee = (userProfit * strategy.performanceFee) / 10000;
                totalRewards += userProfit - fee;
            }
        }
        
        return totalRewards;
    }
    
    function claimRewards(uint256 _strategyId) external nonReentrant {
        uint256 rewards = calculateUserRewards(msg.sender, _strategyId);
        require(rewards > 0, "No rewards to claim");
        
        userStakes[msg.sender][_strategyId].lastRewardClaim = block.timestamp;
        
        require(stakingToken.transfer(msg.sender, rewards), "Transfer failed");
        
        emit RewardsClaimed(msg.sender, _strategyId, rewards);
    }
    
    function getStrategyInfo(uint256 _strategyId) 
        external 
        view 
        returns (Strategy memory) 
    {
        return strategies[_strategyId];
    }
    
    function getUserStake(address _user, uint256 _strategyId) 
        external 
        view 
        returns (Stake memory) 
    {
        return userStakes[_user][_strategyId];
    }
    
    function getUserStrategies(address _user) 
        external 
        view 
        returns (uint256[] memory) 
    {
        return userStrategyIds[_user];
    }
    
    function getStrategyResults(uint256 _strategyId) 
        external 
        view 
        returns (StrategyResult[] memory) 
    {
        return strategyResults[_strategyId];
    }
    
    function pauseContract() external onlyOwner {
        _pause();
    }
    
    function unpauseContract() external onlyOwner {
        _unpause();
    }
    
    function deactivateStrategy(uint256 _strategyId) external {
        require(
            strategies[_strategyId].manager == msg.sender || msg.sender == owner(),
            "Not authorized"
        );
        strategies[_strategyId].active = false;
    }
}