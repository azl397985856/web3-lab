// SPDX-License-Identifier: MIT
pragma solidity >=0.8.20 <0.9.0;

import "forge-std/Test.sol";

// 工具链自检：这条测试能跑通，说明 solc、forge、forge-std 都装好了
contract ToolchainTest is Test {
    function test_compileAndAssert() public pure {
        uint256 sum = 2 + 2;
        assertEq(sum, 4);
    }
}
