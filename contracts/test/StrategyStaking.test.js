const { expect } = require("chai");
const { ethers } = require("hardhat");

describe("StrategyStaking", function () {
  let strategyStaking;
  let mockToken;
  let owner;
  let manager;
  let user1;
  let user2;

  beforeEach(async function () {
    [owner, manager, user1, user2] = await ethers.getSigners();

    // Deploy mock ERC20 token
    const MockERC20 = await ethers.getContractFactory("MockERC20");
    mockToken = await MockERC20.deploy("Test Token", "TEST", ethers.utils.parseEther("1000000"));
    await mockToken.deployed();

    // Deploy StrategyStaking contract
    const StrategyStaking = await ethers.getContractFactory("StrategyStaking");
    strategyStaking = await StrategyStaking.deploy(mockToken.address);
    await strategyStaking.deployed();

    // Mint tokens to users
    await mockToken.mint(user1.address, ethers.utils.parseEther("10000"));
    await mockToken.mint(user2.address, ethers.utils.parseEther("10000"));
    
    // Approve staking contract
    await mockToken.connect(user1).approve(strategyStaking.address, ethers.utils.parseEther("10000"));
    await mockToken.connect(user2).approve(strategyStaking.address, ethers.utils.parseEther("10000"));
  });

  describe("Strategy Creation", function () {
    it("Should create a new strategy", async function () {
      const tx = await strategyStaking.connect(manager).createStrategy(
        "LSTM Strategy",
        "AI-powered trading strategy",
        500 // 5% performance fee
      );

      const receipt = await tx.wait();
      const event = receipt.events.find(e => e.event === "StrategyCreated");
      
      expect(event.args.strategyId).to.equal(1);
      expect(event.args.name).to.equal("LSTM Strategy");
      expect(event.args.manager).to.equal(manager.address);

      const strategy = await strategyStaking.strategies(1);
      expect(strategy.name).to.equal("LSTM Strategy");
      expect(strategy.manager).to.equal(manager.address);
      expect(strategy.performanceFee).to.equal(500);
      expect(strategy.active).to.be.true;
    });

    it("Should reject strategy with excessive performance fee", async function () {
      await expect(
        strategyStaking.connect(manager).createStrategy(
          "High Fee Strategy",
          "Strategy with too high fee",
          2500 // 25% - exceeds MAX_PERFORMANCE_FEE
        )
      ).to.be.revertedWith("Performance fee too high");
    });

    it("Should reject strategy with empty name", async function () {
      await expect(
        strategyStaking.connect(manager).createStrategy(
          "",
          "Strategy with no name",
          500
        )
      ).to.be.revertedWith("Strategy name required");
    });
  });

  describe("Staking", function () {
    beforeEach(async function () {
      // Create a strategy first
      await strategyStaking.connect(manager).createStrategy(
        "Test Strategy",
        "Test strategy for staking",
        500
      );
    });

    it("Should allow users to stake tokens", async function () {
      const stakeAmount = ethers.utils.parseEther("1000");
      
      const tx = await strategyStaking.connect(user1).stakeTokens(1, stakeAmount);
      
      await expect(tx)
        .to.emit(strategyStaking, "Staked")
        .withArgs(user1.address, 1, stakeAmount);

      const userStake = await strategyStaking.userStakes(user1.address, 1);
      expect(userStake.amount).to.equal(stakeAmount);
      expect(userStake.strategyId).to.equal(1);

      const strategy = await strategyStaking.strategies(1);
      expect(strategy.totalStaked).to.equal(stakeAmount);
    });

    it("Should reject staking below minimum amount", async function () {
      const smallAmount = ethers.utils.parseEther("0.5"); // Below MIN_STAKE_AMOUNT
      
      await expect(
        strategyStaking.connect(user1).stakeTokens(1, smallAmount)
      ).to.be.revertedWith("Amount too small");
    });

    it("Should reject staking in inactive strategy", async function () {
      // Deactivate the strategy
      await strategyStaking.connect(manager).deactivateStrategy(1);
      
      const stakeAmount = ethers.utils.parseEther("1000");
      
      await expect(
        strategyStaking.connect(user1).stakeTokens(1, stakeAmount)
      ).to.be.revertedWith("Strategy not active");
    });

    it("Should allow multiple stakes from same user", async function () {
      const firstStake = ethers.utils.parseEther("1000");
      const secondStake = ethers.utils.parseEther("500");
      
      await strategyStaking.connect(user1).stakeTokens(1, firstStake);
      await strategyStaking.connect(user1).stakeTokens(1, secondStake);
      
      const userStake = await strategyStaking.userStakes(user1.address, 1);
      expect(userStake.amount).to.equal(firstStake.add(secondStake));
    });
  });

  describe("Unstaking", function () {
    beforeEach(async function () {
      // Create strategy and stake tokens
      await strategyStaking.connect(manager).createStrategy(
        "Test Strategy",
        "Test strategy for unstaking",
        500
      );
      
      const stakeAmount = ethers.utils.parseEther("1000");
      await strategyStaking.connect(user1).stakeTokens(1, stakeAmount);
    });

    it("Should allow users to unstake tokens", async function () {
      const unstakeAmount = ethers.utils.parseEther("500");
      
      const tx = await strategyStaking.connect(user1).unstakeTokens(1, unstakeAmount);
      
      await expect(tx)
        .to.emit(strategyStaking, "Unstaked")
        .withArgs(user1.address, 1, unstakeAmount);

      const userStake = await strategyStaking.userStakes(user1.address, 1);
      expect(userStake.amount).to.equal(ethers.utils.parseEther("500"));
    });

    it("Should reject unstaking more than staked", async function () {
      const excessiveAmount = ethers.utils.parseEther("2000");
      
      await expect(
        strategyStaking.connect(user1).unstakeTokens(1, excessiveAmount)
      ).to.be.revertedWith("Insufficient staked amount");
    });
  });

  describe("Strategy Results", function () {
    beforeEach(async function () {
      // Create strategy and stake tokens
      await strategyStaking.connect(manager).createStrategy(
        "Test Strategy",
        "Test strategy for results",
        500
      );
      
      const stakeAmount = ethers.utils.parseEther("1000");
      await strategyStaking.connect(user1).stakeTokens(1, stakeAmount);
    });

    it("Should allow strategy manager to record results", async function () {
      const profitLoss = ethers.utils.parseEther("100"); // $100 profit
      const totalValue = ethers.utils.parseEther("1100");
      
      const tx = await strategyStaking.connect(manager).recordStrategyResult(
        1,
        profitLoss,
        totalValue
      );
      
      await expect(tx)
        .to.emit(strategyStaking, "StrategyExecuted")
        .withArgs(1, profitLoss, totalValue);

      const results = await strategyStaking.getStrategyResults(1);
      expect(results.length).to.equal(1);
      expect(results[0].profitLoss).to.equal(profitLoss);
      expect(results[0].totalValue).to.equal(totalValue);
    });

    it("Should reject result recording from non-manager", async function () {
      const profitLoss = ethers.utils.parseEther("100");
      const totalValue = ethers.utils.parseEther("1100");
      
      await expect(
        strategyStaking.connect(user1).recordStrategyResult(1, profitLoss, totalValue)
      ).to.be.revertedWith("Only strategy manager");
    });
  });

  describe("Reward Calculation", function () {
    beforeEach(async function () {
      // Create strategy with 5% performance fee
      await strategyStaking.connect(manager).createStrategy(
        "Test Strategy",
        "Test strategy for rewards",
        500 // 5%
      );
      
      // Two users stake equal amounts
      const stakeAmount = ethers.utils.parseEther("1000");
      await strategyStaking.connect(user1).stakeTokens(1, stakeAmount);
      await strategyStaking.connect(user2).stakeTokens(1, stakeAmount);
    });

    it("Should calculate rewards correctly", async function () {
      // Record a profitable result
      const profitLoss = ethers.utils.parseEther("200"); // $200 profit
      const totalValue = ethers.utils.parseEther("2200");
      
      await strategyStaking.connect(manager).recordStrategyResult(
        1,
        profitLoss,
        totalValue
      );
      
      // Each user should get 50% of profit minus 5% performance fee
      // User share: $100, Performance fee: $5, Net reward: $95
      const expectedReward = ethers.utils.parseEther("95");
      
      const user1Rewards = await strategyStaking.calculateUserRewards(user1.address, 1);
      const user2Rewards = await strategyStaking.calculateUserRewards(user2.address, 1);
      
      expect(user1Rewards).to.equal(expectedReward);
      expect(user2Rewards).to.equal(expectedReward);
    });

    it("Should not calculate rewards for losses", async function () {
      // Record a loss
      const profitLoss = ethers.utils.parseEther("-100"); // $100 loss
      const totalValue = ethers.utils.parseEther("1900");
      
      await strategyStaking.connect(manager).recordStrategyResult(
        1,
        profitLoss,
        totalValue
      );
      
      const user1Rewards = await strategyStaking.calculateUserRewards(user1.address, 1);
      expect(user1Rewards).to.equal(0);
    });
  });

  describe("Access Control", function () {
    it("Should allow owner to pause contract", async function () {
      await strategyStaking.connect(owner).pauseContract();
      
      // Create strategy first
      await strategyStaking.connect(manager).createStrategy(
        "Test Strategy",
        "Test strategy",
        500
      );
      
      const stakeAmount = ethers.utils.parseEther("1000");
      
      await expect(
        strategyStaking.connect(user1).stakeTokens(1, stakeAmount)
      ).to.be.revertedWith("Pausable: paused");
    });

    it("Should allow strategy manager to deactivate strategy", async function () {
      await strategyStaking.connect(manager).createStrategy(
        "Test Strategy",
        "Test strategy",
        500
      );
      
      await strategyStaking.connect(manager).deactivateStrategy(1);
      
      const strategy = await strategyStaking.strategies(1);
      expect(strategy.active).to.be.false;
    });

    it("Should allow owner to deactivate any strategy", async function () {
      await strategyStaking.connect(manager).createStrategy(
        "Test Strategy",
        "Test strategy",
        500
      );
      
      await strategyStaking.connect(owner).deactivateStrategy(1);
      
      const strategy = await strategyStaking.strategies(1);
      expect(strategy.active).to.be.false;
    });
  });

  describe("View Functions", function () {
    beforeEach(async function () {
      await strategyStaking.connect(manager).createStrategy(
        "Test Strategy",
        "Test strategy",
        500
      );
      
      const stakeAmount = ethers.utils.parseEther("1000");
      await strategyStaking.connect(user1).stakeTokens(1, stakeAmount);
    });

    it("Should return strategy info", async function () {
      const strategy = await strategyStaking.getStrategyInfo(1);
      
      expect(strategy.name).to.equal("Test Strategy");
      expect(strategy.manager).to.equal(manager.address);
      expect(strategy.performanceFee).to.equal(500);
    });

    it("Should return user stake info", async function () {
      const userStake = await strategyStaking.getUserStake(user1.address, 1);
      
      expect(userStake.amount).to.equal(ethers.utils.parseEther("1000"));
      expect(userStake.strategyId).to.equal(1);
    });

    it("Should return user strategies", async function () {
      const userStrategies = await strategyStaking.getUserStrategies(user1.address);
      
      expect(userStrategies.length).to.equal(1);
      expect(userStrategies[0]).to.equal(1);
    });
  });
});