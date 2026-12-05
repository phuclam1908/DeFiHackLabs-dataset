// File: @openzeppelin/contracts/utils/Errors.sol
// SPDX-License-Identifier: MIT
// OpenZeppelin Contracts (last updated v5.1.0) (utils/Errors.sol)

pragma solidity ^0.8.20;

/**
 * @dev Collection of common custom errors used in multiple contracts
 *
 * IMPORTANT: Backwards compatibility is not guaranteed in future versions of the library.
 * It is recommended to avoid relying on the error API for critical functionality.
 *
 * _Available since v5.1._
 */
library Errors {
    /**
     * @dev The ETH balance of the account is not enough to perform the operation.
     */
    error InsufficientBalance(uint256 balance, uint256 needed);

    /**
     * @dev A call to an address target failed. The target may have reverted.
     */
    error FailedCall();

    /**
     * @dev The deployment failed.
     */
    error FailedDeployment();

    /**
     * @dev A necessary precompile is missing.
     */
    error MissingPrecompile(address);
}

// File: @openzeppelin/contracts/utils/LowLevelCall.sol
// SPDX-License: MIT
// OpenZeppelin Contracts (last updated v5.6.0) (utils/LowLevelCall.sol)

pragma solidity ^0.8.20;

/**
 * @dev Library of low level call functions that implement different calling strategies to deal with the return data.
 *
 * WARNING: Using this library requires an advanced understanding of Solidity and how the EVM works. It is recommended
 * to use the {Address} library instead.
 */
library LowLevelCall {
    /// @dev Performs a Solidity function call using a low level `call` and ignoring the return data.
    function callNoReturn(address target, bytes memory data) internal returns (bool success) {
        return callNoReturn(target, 0, data);
    }

    /// @dev Same as {callNoReturn-address-bytes}, but allows specifying the value to be sent in the call.
    function callNoReturn(address target, uint256 value, bytes memory data) internal returns (bool success) {
        assembly ("memory-safe") {
            success := call(gas(), target, value, add(data, 0x20), mload(data), 0x00, 0x00)
        }
    }

    /// @dev Performs a Solidity function call using a low level `call` and returns the first 64 bytes of the result
    /// in the scratch space of memory. Useful for functions that return a tuple with two single-word values.
    ///
    /// WARNING: Do not assume that the results are zero if `success` is false. Memory can be already allocated
    /// and this function doesn't zero it out.
    function callReturn64Bytes(
        address target,
        bytes memory data
    ) internal returns (bool success, bytes32 result1, bytes32 result2) {
        return callReturn64Bytes(target, 0, data);
    }

    /// @dev Same as {callReturn64Bytes-address-bytes}, but allows specifying the value to be sent in the call.
    function callReturn64Bytes(
        address target,
        uint256 value,
        bytes memory data
    ) internal returns (bool success, bytes32 result1, bytes32 result2) {
        assembly ("memory-safe") {
            success := call(gas(), target, value, add(data, 0x20), mload(data), 0x00, 0x40)
            result1 := mload(0x00)
            result2 := mload(0x20)
        }
    }

    /// @dev Performs a Solidity function call using a low level `staticcall` and ignoring the return data.
    function staticcallNoReturn(address target, bytes memory data) internal view returns (bool success) {
        assembly ("memory-safe") {
            success := staticcall(gas(), target, add(data, 0x20), mload(data), 0x00, 0x00)
        }
    }

    /// @dev Performs a Solidity function call using a low level `staticcall` and returns the first 64 bytes of the result
    /// in the scratch space of memory. Useful for functions that return a tuple with two single-word values.
    ///
    /// WARNING: Do not assume that the results are zero if `success` is false. Memory can be already allocated
    /// and this function doesn't zero it out.
    function staticcallReturn64Bytes(
        address target,
        bytes memory data
    ) internal view returns (bool success, bytes32 result1, bytes32 result2) {
        assembly ("memory-safe") {
            success := staticcall(gas(), target, add(data, 0x20), mload(data), 0x00, 0x40)
            result1 := mload(0x00)
            result2 := mload(0x20)
        }
    }

    /// @dev Performs a Solidity function call using a low level `delegatecall` and ignoring the return data.
    function delegatecallNoReturn(address target, bytes memory data) internal returns (bool success) {
        assembly ("memory-safe") {
            success := delegatecall(gas(), target, add(data, 0x20), mload(data), 0x00, 0x00)
        }
    }

    /// @dev Performs a Solidity function call using a low level `delegatecall` and returns the first 64 bytes of the result
    /// in the scratch space of memory. Useful for functions that return a tuple with two single-word values.
    ///
    /// WARNING: Do not assume that the results are zero if `success` is false. Memory can be already allocated
    /// and this function doesn't zero it out.
    function delegatecallReturn64Bytes(
        address target,
        bytes memory data
    ) internal returns (bool success, bytes32 result1, bytes32 result2) {
        assembly ("memory-safe") {
            success := delegatecall(gas(), target, add(data, 0x20), mload(data), 0x00, 0x40)
            result1 := mload(0x00)
            result2 := mload(0x20)
        }
    }

    /// @dev Returns the size of the return data buffer.
    function returnDataSize() internal pure returns (uint256 size) {
        assembly ("memory-safe") {
            size := returndatasize()
        }
    }

    /// @dev Returns a buffer containing the return data from the last call.
    function returnData() internal pure returns (bytes memory result) {
        assembly ("memory-safe") {
            result := mload(0x40)
            mstore(result, returndatasize())
            returndatacopy(add(result, 0x20), 0x00, returndatasize())
            mstore(0x40, add(result, add(0x20, returndatasize())))
        }
    }

    /// @dev Revert with the return data from the last call.
    function bubbleRevert() internal pure {
        assembly ("memory-safe") {
            let fmp := mload(0x40)
            returndatacopy(fmp, 0x00, returndatasize())
            revert(fmp, returndatasize())
        }
    }

    function bubbleRevert(bytes memory returndata) internal pure {
        assembly ("memory-safe") {
            revert(add(returndata, 0x20), mload(returndata))
        }
    }
}

// File: @openzeppelin/contracts/utils/Create2.sol
// SPDX-License: MIT
// OpenZeppelin Contracts (last updated v5.5.0) (utils/Create2.sol)

pragma solidity ^0.8.20;




/**
 * @dev Helper to make usage of the `CREATE2` EVM opcode easier and safer.
 * `CREATE2` can be used to compute in advance the address where a smart
 * contract will be deployed, which allows for interesting new mechanisms known
 * as 'counterfactual interactions'.
 *
 * See the https://eips.ethereum.org/EIPS/eip-1014#motivation[EIP] for more
 * information.
 */
library Create2 {
    /**
     * @dev There's no code to deploy.
     */
    error Create2EmptyBytecode();

    /**
     * @dev Deploys a contract using `CREATE2`. The address where the contract
     * will be deployed can be known in advance via {computeAddress}.
     *
     * The bytecode for a contract can be obtained from Solidity with
     * `type(contractName).creationCode`.
     *
     * Requirements:
     *
     * - `bytecode` must not be empty.
     * - `salt` must have not been used for `bytecode` already.
     * - the factory must have a balance of at least `amount`.
     * - if `amount` is non-zero, `bytecode` must have a `payable` constructor.
     */
    function deploy(uint256 amount, bytes32 salt, bytes memory bytecode) internal returns (address addr) {
        if (address(this).balance < amount) {
            revert Errors.InsufficientBalance(address(this).balance, amount);
        }
        if (bytecode.length == 0) {
            revert Create2EmptyBytecode();
        }
        assembly ("memory-safe") {
            addr := create2(amount, add(bytecode, 0x20), mload(bytecode), salt)
        }
        if (addr == address(0)) {
            if (LowLevelCall.returnDataSize() == 0) {
                revert Errors.FailedDeployment();
            } else {
                LowLevelCall.bubbleRevert();
            }
        }
    }

    /**
     * @dev Returns the address where a contract will be stored if deployed via {deploy}. Any change in the
     * `bytecodeHash` or `salt` will result in a new destination address.
     */
    function computeAddress(bytes32 salt, bytes32 bytecodeHash) internal view returns (address) {
        return computeAddress(salt, bytecodeHash, address(this));
    }

    /**
     * @dev Returns the address where a contract will be stored if deployed via {deploy} from a contract located at
     * `deployer`. If `deployer` is this contract's address, returns the same value as {computeAddress}.
     */
    function computeAddress(bytes32 salt, bytes32 bytecodeHash, address deployer) internal pure returns (address addr) {
        assembly ("memory-safe") {
            let ptr := mload(0x40) // Get free memory pointer

            // |                     | ↓ ptr ...  ↓ ptr + 0x0B (start) ...  ↓ ptr + 0x20 ...  ↓ ptr + 0x40 ...   |
            // |---------------------|---------------------------------------------------------------------------|
            // | bytecodeHash        |                                                        CCCCCCCCCCCCC...CC |
            // | salt                |                                      BBBBBBBBBBBBB...BB                   |
            // | deployer            | 000000...0000AAAAAAAAAAAAAAAAAAA...AA                                     |
            // | 0xFF                |            FF                                                             |
            // |---------------------|---------------------------------------------------------------------------|
            // | memory              | 000000...00FFAAAAAAAAAAAAAAAAAAA...AABBBBBBBBBBBBB...BBCCCCCCCCCCCCC...CC |
            // | keccak(start, 0x55) |            ↑↑↑↑↑↑↑↑↑↑↑↑↑↑↑↑↑↑↑↑↑↑↑↑↑↑↑↑↑↑↑↑↑↑↑↑↑↑↑↑↑↑↑↑↑↑↑↑↑↑↑↑↑↑↑↑↑↑↑↑↑↑ |

            mstore(add(ptr, 0x40), bytecodeHash)
            mstore(add(ptr, 0x20), salt)
            mstore(ptr, deployer) // Right-aligned with 12 preceding garbage bytes
            let start := add(ptr, 0x0b) // The hashed data starts at the final garbage byte which we will set to 0xff
            mstore8(start, 0xff)
            addr := and(keccak256(start, 0x55), 0xffffffffffffffffffffffffffffffffffffffff)
        }
    }
}

// File: @openzeppelin/contracts/proxy/Clones.sol
// SPDX-License: MIT
// OpenZeppelin Contracts (last updated v5.5.0) (proxy/Clones.sol)

pragma solidity ^0.8.20;




/**
 * @dev https://eips.ethereum.org/EIPS/eip-1167[ERC-1167] is a standard for
 * deploying minimal proxy contracts, also known as "clones".
 *
 * > To simply and cheaply clone contract functionality in an immutable way, this standard specifies
 * > a minimal bytecode implementation that delegates all calls to a known, fixed address.
 *
 * The library includes functions to deploy a proxy using either `create` (traditional deployment) or `create2`
 * (salted deterministic deployment). It also includes functions to predict the addresses of clones deployed using the
 * deterministic method.
 */
library Clones {
    error CloneArgumentsTooLong();

    /**
     * @dev Deploys and returns the address of a clone that mimics the behavior of `implementation`.
     *
     * This function uses the create opcode, which should never revert.
     *
     * WARNING: This function does not check if `implementation` has code. A clone that points to an address
     * without code cannot be initialized. Initialization calls may appear to be successful when, in reality, they
     * have no effect and leave the clone uninitialized, allowing a third party to initialize it later.
     */
    function clone(address implementation) internal returns (address instance) {
        return clone(implementation, 0);
    }

    /**
     * @dev Same as {xref-Clones-clone-address-}[clone], but with a `value` parameter to send native currency
     * to the new contract.
     *
     * WARNING: This function does not check if `implementation` has code. A clone that points to an address
     * without code cannot be initialized. Initialization calls may appear to be successful when, in reality, they
     * have no effect and leave the clone uninitialized, allowing a third party to initialize it later.
     *
     * NOTE: Using a non-zero value at creation will require the contract using this function (e.g. a factory)
     * to always have enough balance for new deployments. Consider exposing this function under a payable method.
     */
    function clone(address implementation, uint256 value) internal returns (address instance) {
        if (address(this).balance < value) {
            revert Errors.InsufficientBalance(address(this).balance, value);
        }
        assembly ("memory-safe") {
            // Cleans the upper 96 bits of the `implementation` word, then packs the first 3 bytes
            // of the `implementation` address with the bytecode before the address.
            mstore(0x00, or(shr(232, shl(96, implementation)), 0x3d602d80600a3d3981f3363d3d373d3d3d363d73000000))
            // Packs the remaining 17 bytes of `implementation` with the bytecode after the address.
            mstore(0x20, or(shl(120, implementation), 0x5af43d82803e903d91602b57fd5bf3))
            instance := create(value, 0x09, 0x37)
        }
        if (instance == address(0)) {
            revert Errors.FailedDeployment();
        }
    }

    /**
     * @dev Deploys and returns the address of a clone that mimics the behavior of `implementation`.
     *
     * This function uses the create2 opcode and a `salt` to deterministically deploy
     * the clone. Using the same `implementation` and `salt` multiple times will revert, since
     * the clones cannot be deployed twice at the same address.
     *
     * WARNING: This function does not check if `implementation` has code. A clone that points to an address
     * without code cannot be initialized. Initialization calls may appear to be successful when, in reality, they
     * have no effect and leave the clone uninitialized, allowing a third party to initialize it later.
     */
    function cloneDeterministic(address implementation, bytes32 salt) internal returns (address instance) {
        return cloneDeterministic(implementation, salt, 0);
    }

    /**
     * @dev Same as {xref-Clones-cloneDeterministic-address-bytes32-}[cloneDeterministic], but with
     * a `value` parameter to send native currency to the new contract.
     *
     * WARNING: This function does not check if `implementation` has code. A clone that points to an address
     * without code cannot be initialized. Initialization calls may appear to be successful when, in reality, they
     * have no effect and leave the clone uninitialized, allowing a third party to initialize it later.
     *
     * NOTE: Using a non-zero value at creation will require the contract using this function (e.g. a factory)
     * to always have enough balance for new deployments. Consider exposing this function under a payable method.
     */
    function cloneDeterministic(
        address implementation,
        bytes32 salt,
        uint256 value
    ) internal returns (address instance) {
        if (address(this).balance < value) {
            revert Errors.InsufficientBalance(address(this).balance, value);
        }
        assembly ("memory-safe") {
            // Cleans the upper 96 bits of the `implementation` word, then packs the first 3 bytes
            // of the `implementation` address with the bytecode before the address.
            mstore(0x00, or(shr(232, shl(96, implementation)), 0x3d602d80600a3d3981f3363d3d373d3d3d363d73000000))
            // Packs the remaining 17 bytes of `implementation` with the bytecode after the address.
            mstore(0x20, or(shl(120, implementation), 0x5af43d82803e903d91602b57fd5bf3))
            instance := create2(value, 0x09, 0x37, salt)
        }
        if (instance == address(0)) {
            revert Errors.FailedDeployment();
        }
    }

    /**
     * @dev Computes the address of a clone deployed using {Clones-cloneDeterministic}.
     */
    function predictDeterministicAddress(
        address implementation,
        bytes32 salt,
        address deployer
    ) internal pure returns (address predicted) {
        assembly ("memory-safe") {
            let ptr := mload(0x40)
            mstore(add(ptr, 0x38), deployer)
            mstore(add(ptr, 0x24), 0x5af43d82803e903d91602b57fd5bf3ff)
            mstore(add(ptr, 0x14), implementation)
            mstore(ptr, 0x3d602d80600a3d3981f3363d3d373d3d3d363d73)
            mstore(add(ptr, 0x58), salt)
            mstore(add(ptr, 0x78), keccak256(add(ptr, 0x0c), 0x37))
            predicted := and(keccak256(add(ptr, 0x43), 0x55), 0xffffffffffffffffffffffffffffffffffffffff)
        }
    }

    /**
     * @dev Computes the address of a clone deployed using {Clones-cloneDeterministic}.
     */
    function predictDeterministicAddress(
        address implementation,
        bytes32 salt
    ) internal view returns (address predicted) {
        return predictDeterministicAddress(implementation, salt, address(this));
    }

    /**
     * @dev Deploys and returns the address of a clone that mimics the behavior of `implementation` with custom
     * immutable arguments. These are provided through `args` and cannot be changed after deployment. To
     * access the arguments within the implementation, use {fetchCloneArgs}.
     *
     * This function uses the create opcode, which should never revert.
     *
     * WARNING: This function does not check if `implementation` has code. A clone that points to an address
     * without code cannot be initialized. Initialization calls may appear to be successful when, in reality, they
     * have no effect and leave the clone uninitialized, allowing a third party to initialize it later.
     */
    function cloneWithImmutableArgs(address implementation, bytes memory args) internal returns (address instance) {
        return cloneWithImmutableArgs(implementation, args, 0);
    }

    /**
     * @dev Same as {xref-Clones-cloneWithImmutableArgs-address-bytes-}[cloneWithImmutableArgs], but with a `value`
     * parameter to send native currency to the new contract.
     *
     * WARNING: This function does not check if `implementation` has code. A clone that points to an address
     * without code cannot be initialized. Initialization calls may appear to be successful when, in reality, they
     * have no effect and leave the clone uninitialized, allowing a third party to initialize it later.
     *
     * NOTE: Using a non-zero value at creation will require the contract using this function (e.g. a factory)
     * to always have enough balance for new deployments. Consider exposing this function under a payable method.
     */
    function cloneWithImmutableArgs(
        address implementation,
        bytes memory args,
        uint256 value
    ) internal returns (address instance) {
        if (address(this).balance < value) {
            revert Errors.InsufficientBalance(address(this).balance, value);
        }
        bytes memory bytecode = _cloneCodeWithImmutableArgs(implementation, args);
        assembly ("memory-safe") {
            instance := create(value, add(bytecode, 0x20), mload(bytecode))
        }
        if (instance == address(0)) {
            revert Errors.FailedDeployment();
        }
    }

    /**
     * @dev Deploys and returns the address of a clone that mimics the behavior of `implementation` with custom
     * immutable arguments. These are provided through `args` and cannot be changed after deployment. To
     * access the arguments within the implementation, use {fetchCloneArgs}.
     *
     * This function uses the create2 opcode and a `salt` to deterministically deploy the clone. Using the same
     * `implementation`, `args` and `salt` multiple times will revert, since the clones cannot be deployed twice
     * at the same address.
     *
     * WARNING: This function does not check if `implementation` has code. A clone that points to an address
     * without code cannot be initialized. Initialization calls may appear to be successful when, in reality, they
     * have no effect and leave the clone uninitialized, allowing a third party to initialize it later.
     */
    function cloneDeterministicWithImmutableArgs(
        address implementation,
        bytes memory args,
        bytes32 salt
    ) internal returns (address instance) {
        return cloneDeterministicWithImmutableArgs(implementation, args, salt, 0);
    }

    /**
     * @dev Same as {xref-Clones-cloneDeterministicWithImmutableArgs-address-bytes-bytes32-}[cloneDeterministicWithImmutableArgs],
     * but with a `value` parameter to send native currency to the new contract.
     *
     * WARNING: This function does not check if `implementation` has code. A clone that points to an address
     * without code cannot be initialized. Initialization calls may appear to be successful when, in reality, they
     * have no effect and leave the clone uninitialized, allowing a third party to initialize it later.
     *
     * NOTE: Using a non-zero value at creation will require the contract using this function (e.g. a factory)
     * to always have enough balance for new deployments. Consider exposing this function under a payable method.
     */
    function cloneDeterministicWithImmutableArgs(
        address implementation,
        bytes memory args,
        bytes32 salt,
        uint256 value
    ) internal returns (address instance) {
        bytes memory bytecode = _cloneCodeWithImmutableArgs(implementation, args);
        return Create2.deploy(value, salt, bytecode);
    }

    /**
     * @dev Computes the address of a clone deployed using {Clones-cloneDeterministicWithImmutableArgs}.
     */
    function predictDeterministicAddressWithImmutableArgs(
        address implementation,
        bytes memory args,
        bytes32 salt,
        address deployer
    ) internal pure returns (address predicted) {
        bytes memory bytecode = _cloneCodeWithImmutableArgs(implementation, args);
        return Create2.computeAddress(salt, keccak256(bytecode), deployer);
    }

    /**
     * @dev Computes the address of a clone deployed using {Clones-cloneDeterministicWithImmutableArgs}.
     */
    function predictDeterministicAddressWithImmutableArgs(
        address implementation,
        bytes memory args,
        bytes32 salt
    ) internal view returns (address predicted) {
        return predictDeterministicAddressWithImmutableArgs(implementation, args, salt, address(this));
    }

    /**
     * @dev Get the immutable args attached to a clone.
     *
     * - If `instance` is a clone that was deployed using `clone` or `cloneDeterministic`, this
     *   function will return an empty array.
     * - If `instance` is a clone that was deployed using `cloneWithImmutableArgs` or
     *   `cloneDeterministicWithImmutableArgs`, this function will return the args array used at
     *   creation.
     * - If `instance` is NOT a clone deployed using this library, the behavior is undefined. This
     *   function should only be used to check addresses that are known to be clones.
     */
    function fetchCloneArgs(address instance) internal view returns (bytes memory) {
        bytes memory result = new bytes(instance.code.length - 0x2d); // revert if length is too short
        assembly ("memory-safe") {
            extcodecopy(instance, add(result, 0x20), 0x2d, mload(result))
        }
        return result;
    }

    /**
     * @dev Helper that prepares the initcode of the proxy with immutable args.
     *
     * An assembly variant of this function requires copying the `args` array, which can be efficiently done using
     * `mcopy`. Unfortunately, that opcode is not available before cancun. A pure solidity implementation using
     * abi.encodePacked is more expensive but also more portable and easier to review.
     *
     * NOTE: https://eips.ethereum.org/EIPS/eip-170[EIP-170] limits the length of the contract code to 24576 bytes.
     * With the proxy code taking 45 bytes, that limits the length of the immutable args to 24531 bytes.
     */
    function _cloneCodeWithImmutableArgs(
        address implementation,
        bytes memory args
    ) private pure returns (bytes memory) {
        if (args.length > 0x5fd3) revert CloneArgumentsTooLong();
        return
            abi.encodePacked(
                hex"61",
                uint16(args.length + 0x2d),
                hex"3d81600a3d39f3363d3d373d3d3d363d73",
                implementation,
                hex"5af43d82803e903d91602b57fd5bf3",
                args
            );
    }
}

// File: contracts/LaunchTokenAuto.sol
// SPDX-License: MIT
pragma solidity ^0.8.24;

interface IERC20Pay {
    function transfer(address to, uint256 amount) external returns (bool);
}

// ERC20 that keeps an on-chain list of its real holders so the factory can PUSH paired-asset rewards
// to everyone in a single permissionless call — no per-holder claim. The v4 pool and the factory are
// excluded from the holder list so pooled/transient balances never receive rewards.
contract LaunchTokenAuto {
    string public name;
    string public symbol;
    uint8 public constant decimals = 18;
    uint256 public totalSupply;
    mapping(address => uint256) public balanceOf;
    mapping(address => mapping(address => uint256)) public allowance;

    address public launcher;
    address public pairedStock;
    string public description;
    string public image;
    string public website;
    string public twitter;
    bool private _initialized;

    address public constant POOL_MANAGER = 0x000000000004444c5dc75cB358380D2e3dE08A90;
    address public feeManager;    // the launchpad factory
    address public rewardToken;   // == pairedStock
    bool public holdersShare;     // true => push to holders; false => dev-only

    mapping(address => bool) public excludedFromRewards;
    address[] public holderList;               // enumerable, real holders only
    mapping(address => uint256) public holderIndex; // 1-based; 0 = not a listed holder

    event Transfer(address indexed from, address indexed to, uint256 value);
    event Approval(address indexed owner, address indexed spender, uint256 value);
    event RewardsPushed(uint256 amount, uint256 holders);

    function initialize(
        string calldata name_,
        string calldata symbol_,
        uint256 supply_,
        address to_,
        address pairedStock_,
        string calldata description_,
        string calldata image_,
        string calldata website_,
        string calldata twitter_,
        bool holdersShare_
    ) external {
        require(!_initialized, "initialized");
        _initialized = true;
        name = name_;
        symbol = symbol_;
        launcher = to_;
        pairedStock = pairedStock_;
        rewardToken = pairedStock_;
        feeManager = msg.sender;
        holdersShare = holdersShare_;
        description = description_;
        image = image_;
        website = website_;
        twitter = twitter_;

        excludedFromRewards[msg.sender] = true;   // factory
        excludedFromRewards[POOL_MANAGER] = true;  // the pool

        totalSupply = supply_;
        balanceOf[to_] = supply_; // to_ == factory == excluded
        emit Transfer(address(0), to_, supply_);
    }

    function meta() external view returns (string memory, string memory, string memory, string memory, address) {
        return (description, image, website, twitter, pairedStock);
    }

    function holderCount() external view returns (uint256) {
        return holderList.length;
    }

    function approve(address spender, uint256 value) external returns (bool) {
        allowance[msg.sender][spender] = value;
        emit Approval(msg.sender, spender, value);
        return true;
    }

    function transfer(address to, uint256 value) external returns (bool) {
        return _transfer(msg.sender, to, value);
    }

    function transferFrom(address from, address to, uint256 value) external returns (bool) {
        uint256 a = allowance[from][msg.sender];
        if (a != type(uint256).max) {
            require(a >= value, "allowance");
            allowance[from][msg.sender] = a - value;
        }
        return _transfer(from, to, value);
    }

    function _transfer(address from, address to, uint256 value) internal returns (bool) {
        require(to != address(0), "zero");
        uint256 bal = balanceOf[from];
        require(bal >= value, "balance");
        unchecked {
            balanceOf[from] = bal - value;
            balanceOf[to] += value;
        }
        _syncHolder(to);
        _syncHolder(from);
        emit Transfer(from, to, value);
        return true;
    }

    function _syncHolder(address a) internal {
        if (excludedFromRewards[a]) return;
        bool listed = holderIndex[a] != 0;
        if (balanceOf[a] > 0 && !listed) {
            holderList.push(a);
            holderIndex[a] = holderList.length;
        } else if (balanceOf[a] == 0 && listed) {
            uint256 idx = holderIndex[a];
            address last = holderList[holderList.length - 1];
            holderList[idx - 1] = last;
            holderIndex[last] = idx;
            holderList.pop();
            holderIndex[a] = 0;
        }
    }

    // Factory sends `amount` of rewardToken here then calls this: pay every listed holder pro-rata.
    // Permissionless trigger lives on the factory (harvest); this is factory-gated so funds are real.
    function pushDistribute(uint256 amount) external {
        require(msg.sender == feeManager, "manager");
        uint256 n = holderList.length;
        if (n == 0 || amount == 0) return;
        uint256 total;
        for (uint256 i; i < n; i++) total += balanceOf[holderList[i]];
        if (total == 0) return;
        for (uint256 i; i < n; i++) {
            address h = holderList[i];
            uint256 share = (amount * balanceOf[h]) / total;
            if (share > 0) IERC20Pay(rewardToken).transfer(h, share);
        }
        emit RewardsPushed(amount, n);
    }

    // Factory burns the launched-token side of collected fees (deflationary).
    function burn(uint256 amount) external {
        require(msg.sender == feeManager, "manager");
        uint256 bal = balanceOf[msg.sender];
        require(bal >= amount, "balance");
        unchecked {
            balanceOf[msg.sender] = bal - amount;
            totalSupply -= amount;
        }
        emit Transfer(msg.sender, address(0), amount);
    }
}

// File: contracts/LaunchpadFactoryAuto.sol
// SPDX-License: MIT
pragma solidity ^0.8.24;




interface IPermit2 {
    function approve(address token, address spender, uint160 amount, uint48 expiration) external;
}

interface IPositionManager {
    function multicall(bytes[] calldata data) external payable returns (bytes[] memory);
    function modifyLiquidities(bytes calldata unlockData, uint256 deadline) external payable;
    function nextTokenId() external view returns (uint256);
}

interface IUniversalRouter {
    function execute(bytes calldata commands, bytes[] calldata inputs, uint256 deadline) external payable;
}

interface IWETH {
    function deposit() external payable;
    function approve(address spender, uint256 amount) external returns (bool);
}

interface IERC20Min {
    function approve(address spender, uint256 amount) external returns (bool);
    function transfer(address to, uint256 amount) external returns (bool);
    function transferFrom(address from, address to, uint256 amount) external returns (bool);
    function balanceOf(address a) external view returns (uint256);
}

// Same one-tx launch as LaunchpadFactory, but the token is LaunchTokenAuto and rewards are PUSHED
// to every holder in a single permissionless harvest() — no per-holder claim. The caller of harvest
// keeps a small keeper cut of the rewards to cover their gas, so anyone is incentivised to trigger it.
contract LaunchpadFactoryAuto {
    address public immutable implementation;
    address public owner; // protocol: receives 10% of all fees
    address public constant PERMIT2 = 0x000000000022D473030F116dDEE9F6B43aC78BA3;
    address public constant POSITION_MANAGER = 0xbD216513d74C8cf14cf4747E6AaA6420FF64ee9e;
    address public constant UNIVERSAL_ROUTER = 0x66a9893cC07D91D95644AEDD05D03f95e1dBA8Af;
    address public constant WETH = 0xC02aaA39b223FE8D0A0e5C4F27eAD9083C756Cc2;

    uint24 public constant FEE = 10000;
    int24 public constant TICK_SPACING = 200;
    uint256 public constant PROTOCOL_BPS = 1000; // 10% to protocol
    uint256 public constant KEEPER_BPS = 100;    // 1% to whoever triggers harvest (gas comp)

    address[] public launches;
    mapping(address => address) public launcherOf;
    mapping(address => uint256) public positionIdOf;

    event Launched(address indexed token, address indexed launcher, address indexed pairedStock, string name, string symbol);
    event Harvested(address indexed token, address indexed keeper, uint256 toHolders, uint256 protocol, uint256 keeperCut, uint256 burnt);

    struct Params {
        string name;
        string symbol;
        uint256 supply;
        address pairedStock;
        uint256 seedAmount;
        bytes32 salt;
        string description;
        string image;
        string website;
        string twitter;
        bool holdersShare;
    }

    // The dev's initial buys, all paid by the dev in one launch tx. amounts[0]/recipients[0] is the
    // dev buy; up to 4 more seed the anti-snipe wallets. `totalPayIn` of `payAsset` is converted to
    // the paired asset (via preCommands when cross-asset), then split across the buys by `amounts`.
    struct SeedBuys {
        address payAsset;
        uint256 totalPayIn;
        bytes preCommands;
        bytes[] preInputs;
        uint128[] amounts;
        address[] recipients;
    }

    struct PoolKey {
        address currency0;
        address currency1;
        uint24 fee;
        int24 tickSpacing;
        address hooks;
    }

    struct ExactInputSingleParams {
        PoolKey poolKey;
        bool zeroForOne;
        uint128 amountIn;
        uint128 amountOutMinimum;
        bytes hookData;
    }

    constructor() {
        owner = msg.sender;
        implementation = address(new LaunchTokenAuto());
    }

    function predict(bytes32 salt) external view returns (address) {
        return Clones.predictDeterministicAddress(implementation, salt, address(this));
    }

    function launch(
        Params calldata p,
        bytes calldata initCalldata,
        bytes calldata modifyCalldata,
        SeedBuys calldata sb
    ) external payable returns (address token) {
        token = Clones.cloneDeterministic(implementation, p.salt);
        LaunchTokenAuto(token).initialize(
            p.name, p.symbol, p.supply, address(this), p.pairedStock, p.description, p.image, p.website, p.twitter, p.holdersShare
        );

        LaunchTokenAuto(token).approve(PERMIT2, p.seedAmount);
        IPermit2(PERMIT2).approve(token, POSITION_MANAGER, uint160(p.seedAmount), type(uint48).max);

        positionIdOf[token] = IPositionManager(POSITION_MANAGER).nextTokenId();
        bytes[] memory calls = new bytes[](2);
        calls[0] = initCalldata;
        calls[1] = modifyCalldata;
        IPositionManager(POSITION_MANAGER).multicall(calls);

        if (sb.totalPayIn > 0) _seedBuys(token, p.pairedStock, sb);

        uint256 leftover = LaunchTokenAuto(token).balanceOf(address(this));
        if (leftover > 0) LaunchTokenAuto(token).transfer(msg.sender, leftover);

        uint256 dust = address(this).balance;
        if (dust > 0) {
            (bool ok, ) = msg.sender.call{value: dust}("");
            require(ok, "refund failed");
        }

        launches.push(token);
        launcherOf[token] = msg.sender;
        emit Launched(token, msg.sender, p.pairedStock, p.name, p.symbol);
    }

    // Permissionless: collect the pool fees, burn the launched-token side, then split the paired side
    // 10% protocol / 1% keeper (to whoever called this) / the rest PUSHED to every holder pro-rata.
    function harvest(address token) external {
        uint256 tokenId = positionIdOf[token];
        require(tokenId != 0, "unknown");
        address paired = LaunchTokenAuto(token).pairedStock();
        (address c0, address c1) = token < paired ? (token, paired) : (paired, token);

        uint256 pairedBefore = IERC20Min(paired).balanceOf(address(this));

        bytes[] memory params = new bytes[](2);
        params[0] = abi.encode(tokenId, uint256(0), uint128(0), uint128(0), bytes("")); // DECREASE_LIQUIDITY (collect)
        params[1] = abi.encode(c0, c1, address(this));                                   // TAKE_PAIR to factory
        IPositionManager(POSITION_MANAGER).modifyLiquidities(abi.encode(hex"0111", params), block.timestamp + 300);

        uint256 tokFees = LaunchTokenAuto(token).balanceOf(address(this));
        if (tokFees > 0) LaunchTokenAuto(token).burn(tokFees);

        uint256 pairedFees = IERC20Min(paired).balanceOf(address(this)) - pairedBefore;
        if (pairedFees == 0) {
            emit Harvested(token, msg.sender, 0, 0, 0, tokFees);
            return;
        }

        uint256 protocolCut = (pairedFees * PROTOCOL_BPS) / 10000;
        uint256 keeperCut = (pairedFees * KEEPER_BPS) / 10000;
        uint256 userCut = pairedFees - protocolCut - keeperCut;
        if (protocolCut > 0) IERC20Min(paired).transfer(owner, protocolCut);
        if (keeperCut > 0) IERC20Min(paired).transfer(msg.sender, keeperCut);

        if (LaunchTokenAuto(token).holdersShare() && LaunchTokenAuto(token).holderCount() > 0) {
            IERC20Min(paired).transfer(token, userCut);
            LaunchTokenAuto(token).pushDistribute(userCut);
        } else {
            IERC20Min(paired).transfer(launcherOf[token], userCut);
        }
        emit Harvested(token, msg.sender, userCut, protocolCut, keeperCut, tokFees);
    }

    function _seedBuys(address token, address pairedStock, SeedBuys calldata sb) internal {
        uint256 n = sb.amounts.length;
        require(n == sb.recipients.length && n >= 1 && n <= 5, "buys"); // dev + up to 4 anti-snipe wallets

        // 1) acquire the total pay asset (dev pays for all of it)
        if (sb.payAsset == WETH) {
            require(msg.value >= sb.totalPayIn, "eth < payIn");
            IWETH(WETH).deposit{value: sb.totalPayIn}();
        } else {
            require(IERC20Min(sb.payAsset).transferFrom(msg.sender, address(this), sb.totalPayIn), "pull pay");
        }

        // 2) convert it all to the paired asset if the dev pays with something else
        if (sb.payAsset != pairedStock) {
            _approveRouter(sb.payAsset, sb.totalPayIn);
            IUniversalRouter(UNIVERSAL_ROUTER).execute(sb.preCommands, sb.preInputs, block.timestamp + 300);
        }

        // 3) split the paired across the buys, buy, and drop the tokens to each recipient
        uint256 totalPaired = IERC20Min(pairedStock).balanceOf(address(this));
        if (totalPaired == 0) return;
        uint256 sumAmounts;
        for (uint256 i; i < n; i++) sumAmounts += sb.amounts[i];
        require(sumAmounts > 0, "amounts");
        _approveRouter(pairedStock, totalPaired);

        uint256 allocated;
        for (uint256 i; i < n; i++) {
            uint256 share = i == n - 1 ? totalPaired - allocated : (totalPaired * sb.amounts[i]) / sumAmounts;
            allocated += share;
            if (share == 0) continue;
            uint256 balBefore = LaunchTokenAuto(token).balanceOf(address(this));
            _v4Buy(token, pairedStock, share);
            uint256 bought = LaunchTokenAuto(token).balanceOf(address(this)) - balBefore;
            if (bought > 0) LaunchTokenAuto(token).transfer(sb.recipients[i], bought);
        }

        uint256 stuck = IERC20Min(pairedStock).balanceOf(address(this));
        if (stuck > 0) IERC20Min(pairedStock).transfer(msg.sender, stuck);
    }

    function _approveRouter(address asset, uint256 amount) internal {
        IERC20Min(asset).approve(PERMIT2, amount);
        IPermit2(PERMIT2).approve(asset, UNIVERSAL_ROUTER, uint160(amount), type(uint48).max);
    }

    function _v4Buy(address token, address paired, uint256 amountIn) internal {
        (address c0, address c1) = paired < token ? (paired, token) : (token, paired);
        PoolKey memory key = PoolKey(c0, c1, FEE, TICK_SPACING, address(0));
        ExactInputSingleParams memory sp = ExactInputSingleParams(key, paired == c0, uint128(amountIn), 0, "");

        bytes[] memory params = new bytes[](3);
        params[0] = abi.encode(sp);
        params[1] = abi.encode(paired, amountIn);
        params[2] = abi.encode(token, uint256(0));

        bytes[] memory inputs = new bytes[](1);
        inputs[0] = abi.encode(hex"060c0f", params);

        IUniversalRouter(UNIVERSAL_ROUTER).execute(hex"10", inputs, block.timestamp + 300);
    }

    function launchesCount() external view returns (uint256) {
        return launches.length;
    }

    function allLaunches() external view returns (address[] memory) {
        return launches;
    }

    receive() external payable {}
}

