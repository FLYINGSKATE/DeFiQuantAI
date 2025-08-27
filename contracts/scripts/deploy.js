const { ethers } = require("hardhat");

async function main() {
  console.log("Deploying DeFiQuantAI contracts...");

  // Get the deployer account
  const [deployer] = await ethers.getSigners();
  console.log("Deploying contracts with account:", deployer.address);
  console.log("Account balance:", (await deployer.getBalance()).toString());

  // Deploy a mock ERC20 token for testing (in production, use existing tokens)
  const MockToken = await ethers.getContractFactory("MockERC20");
  const mockToken = await MockToken.deploy("DeFiQuant Token", "DQT", ethers.utils.parseEther("1000000"));
  await mockToken.deployed();
  console.log("Mock Token deployed to:", mockToken.address);

  // Deploy the StrategyStaking contract
  const StrategyStaking = await ethers.getContractFactory("StrategyStaking");
  const strategyStaking = await StrategyStaking.deploy(mockToken.address);
  await strategyStaking.deployed();
  console.log("StrategyStaking deployed to:", strategyStaking.address);

  // Create a sample strategy
  const tx = await strategyStaking.createStrategy(
    "LSTM Price Prediction",
    "AI-powered cryptocurrency price prediction using LSTM neural networks",
    500 // 5% performance fee
  );
  await tx.wait();
  console.log("Sample strategy created");

  // Save deployment addresses
  const deploymentInfo = {
    network: hre.network.name,
    mockToken: mockToken.address,
    strategyStaking: strategyStaking.address,
    deployer: deployer.address,
    timestamp: new Date().toISOString()
  };

  console.log("Deployment completed:", deploymentInfo);
}

main()
  .then(() => process.exit(0))
  .catch((error) => {
    console.error(error);
    process.exit(1);
  });