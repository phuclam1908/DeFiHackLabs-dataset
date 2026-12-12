// File: lib/openzeppelin-contracts/contracts/token/ERC20/IERC20.sol
// SPDX-License-Identifier: MIT
// OpenZeppelin Contracts (last updated v5.4.0) (token/ERC20/IERC20.sol)

pragma solidity >=0.4.16;

/**
 * @dev Interface of the ERC-20 standard as defined in the ERC.
 */
interface IERC20 {
    /**
     * @dev Emitted when `value` tokens are moved from one account (`from`) to
     * another (`to`).
     *
     * Note that `value` may be zero.
     */
    event Transfer(address indexed from, address indexed to, uint256 value);

    /**
     * @dev Emitted when the allowance of a `spender` for an `owner` is set by
     * a call to {approve}. `value` is the new allowance.
     */
    event Approval(address indexed owner, address indexed spender, uint256 value);

    /**
     * @dev Returns the value of tokens in existence.
     */
    function totalSupply() external view returns (uint256);

    /**
     * @dev Returns the value of tokens owned by `account`.
     */
    function balanceOf(address account) external view returns (uint256);

    /**
     * @dev Moves a `value` amount of tokens from the caller's account to `to`.
     *
     * Returns a boolean value indicating whether the operation succeeded.
     *
     * Emits a {Transfer} event.
     */
    function transfer(address to, uint256 value) external returns (bool);

    /**
     * @dev Returns the remaining number of tokens that `spender` will be
     * allowed to spend on behalf of `owner` through {transferFrom}. This is
     * zero by default.
     *
     * This value changes when {approve} or {transferFrom} are called.
     */
    function allowance(address owner, address spender) external view returns (uint256);

    /**
     * @dev Sets a `value` amount of tokens as the allowance of `spender` over the
     * caller's tokens.
     *
     * Returns a boolean value indicating whether the operation succeeded.
     *
     * IMPORTANT: Beware that changing an allowance with this method brings the risk
     * that someone may use both the old and the new allowance by unfortunate
     * transaction ordering. One possible solution to mitigate this race
     * condition is to first reduce the spender's allowance to 0 and set the
     * desired value afterwards:
     * https://github.com/ethereum/EIPs/issues/20#issuecomment-263524729
     *
     * Emits an {Approval} event.
     */
    function approve(address spender, uint256 value) external returns (bool);

    /**
     * @dev Moves a `value` amount of tokens from `from` to `to` using the
     * allowance mechanism. `value` is then deducted from the caller's
     * allowance.
     *
     * Returns a boolean value indicating whether the operation succeeded.
     *
     * Emits a {Transfer} event.
     */
    function transferFrom(address from, address to, uint256 value) external returns (bool);
}

// File: lib/openzeppelin-contracts/contracts/token/ERC20/extensions/IERC20Metadata.sol
// SPDX-License: MIT
// OpenZeppelin Contracts (last updated v5.4.0) (token/ERC20/extensions/IERC20Metadata.sol)

pragma solidity >=0.6.2;



/**
 * @dev Interface for the optional metadata functions from the ERC-20 standard.
 */
interface IERC20Metadata is IERC20 {
    /**
     * @dev Returns the name of the token.
     */
    function name() external view returns (string memory);

    /**
     * @dev Returns the symbol of the token.
     */
    function symbol() external view returns (string memory);

    /**
     * @dev Returns the decimals places of the token.
     */
    function decimals() external view returns (uint8);
}

// File: lib/openzeppelin-contracts/contracts/proxy/utils/Initializable.sol
// SPDX-License: MIT
// OpenZeppelin Contracts (last updated v5.3.0) (proxy/utils/Initializable.sol)

pragma solidity ^0.8.20;

/**
 * @dev This is a base contract to aid in writing upgradeable contracts, or any kind of contract that will be deployed
 * behind a proxy. Since proxied contracts do not make use of a constructor, it's common to move constructor logic to an
 * external initializer function, usually called `initialize`. It then becomes necessary to protect this initializer
 * function so it can only be called once. The {initializer} modifier provided by this contract will have this effect.
 *
 * The initialization functions use a version number. Once a version number is used, it is consumed and cannot be
 * reused. This mechanism prevents re-execution of each "step" but allows the creation of new initialization steps in
 * case an upgrade adds a module that needs to be initialized.
 *
 * For example:
 *
 * [.hljs-theme-light.nopadding]
 * ```solidity
 * contract MyToken is ERC20Upgradeable {
 *     function initialize() initializer public {
 *         __ERC20_init("MyToken", "MTK");
 *     }
 * }
 *
 * contract MyTokenV2 is MyToken, ERC20PermitUpgradeable {
 *     function initializeV2() reinitializer(2) public {
 *         __ERC20Permit_init("MyToken");
 *     }
 * }
 * ```
 *
 * TIP: To avoid leaving the proxy in an uninitialized state, the initializer function should be called as early as
 * possible by providing the encoded function call as the `_data` argument to {ERC1967Proxy-constructor}.
 *
 * CAUTION: When used with inheritance, manual care must be taken to not invoke a parent initializer twice, or to ensure
 * that all initializers are idempotent. This is not verified automatically as constructors are by Solidity.
 *
 * [CAUTION]
 * ====
 * Avoid leaving a contract uninitialized.
 *
 * An uninitialized contract can be taken over by an attacker. This applies to both a proxy and its implementation
 * contract, which may impact the proxy. To prevent the implementation contract from being used, you should invoke
 * the {_disableInitializers} function in the constructor to automatically lock it when it is deployed:
 *
 * [.hljs-theme-light.nopadding]
 * ```
 * /// @custom:oz-upgrades-unsafe-allow constructor
 * constructor() {
 *     _disableInitializers();
 * }
 * ```
 * ====
 */
abstract contract Initializable {
    /**
     * @dev Storage of the initializable contract.
     *
     * It's implemented on a custom ERC-7201 namespace to reduce the risk of storage collisions
     * when using with upgradeable contracts.
     *
     * @custom:storage-location erc7201:openzeppelin.storage.Initializable
     */
    struct InitializableStorage {
        /**
         * @dev Indicates that the contract has been initialized.
         */
        uint64 _initialized;
        /**
         * @dev Indicates that the contract is in the process of being initialized.
         */
        bool _initializing;
    }

    // keccak256(abi.encode(uint256(keccak256("openzeppelin.storage.Initializable")) - 1)) & ~bytes32(uint256(0xff))
    bytes32 private constant INITIALIZABLE_STORAGE = 0xf0c57e16840df040f15088dc2f81fe391c3923bec73e23a9662efc9c229c6a00;

    /**
     * @dev The contract is already initialized.
     */
    error InvalidInitialization();

    /**
     * @dev The contract is not initializing.
     */
    error NotInitializing();

    /**
     * @dev Triggered when the contract has been initialized or reinitialized.
     */
    event Initialized(uint64 version);

    /**
     * @dev A modifier that defines a protected initializer function that can be invoked at most once. In its scope,
     * `onlyInitializing` functions can be used to initialize parent contracts.
     *
     * Similar to `reinitializer(1)`, except that in the context of a constructor an `initializer` may be invoked any
     * number of times. This behavior in the constructor can be useful during testing and is not expected to be used in
     * production.
     *
     * Emits an {Initialized} event.
     */
    modifier initializer() {
        // solhint-disable-next-line var-name-mixedcase
        InitializableStorage storage $ = _getInitializableStorage();

        // Cache values to avoid duplicated sloads
        bool isTopLevelCall = !$._initializing;
        uint64 initialized = $._initialized;

        // Allowed calls:
        // - initialSetup: the contract is not in the initializing state and no previous version was
        //                 initialized
        // - construction: the contract is initialized at version 1 (no reinitialization) and the
        //                 current contract is just being deployed
        bool initialSetup = initialized == 0 && isTopLevelCall;
        bool construction = initialized == 1 && address(this).code.length == 0;

        if (!initialSetup && !construction) {
            revert InvalidInitialization();
        }
        $._initialized = 1;
        if (isTopLevelCall) {
            $._initializing = true;
        }
        _;
        if (isTopLevelCall) {
            $._initializing = false;
            emit Initialized(1);
        }
    }

    /**
     * @dev A modifier that defines a protected reinitializer function that can be invoked at most once, and only if the
     * contract hasn't been initialized to a greater version before. In its scope, `onlyInitializing` functions can be
     * used to initialize parent contracts.
     *
     * A reinitializer may be used after the original initialization step. This is essential to configure modules that
     * are added through upgrades and that require initialization.
     *
     * When `version` is 1, this modifier is similar to `initializer`, except that functions marked with `reinitializer`
     * cannot be nested. If one is invoked in the context of another, execution will revert.
     *
     * Note that versions can jump in increments greater than 1; this implies that if multiple reinitializers coexist in
     * a contract, executing them in the right order is up to the developer or operator.
     *
     * WARNING: Setting the version to 2**64 - 1 will prevent any future reinitialization.
     *
     * Emits an {Initialized} event.
     */
    modifier reinitializer(uint64 version) {
        // solhint-disable-next-line var-name-mixedcase
        InitializableStorage storage $ = _getInitializableStorage();

        if ($._initializing || $._initialized >= version) {
            revert InvalidInitialization();
        }
        $._initialized = version;
        $._initializing = true;
        _;
        $._initializing = false;
        emit Initialized(version);
    }

    /**
     * @dev Modifier to protect an initialization function so that it can only be invoked by functions with the
     * {initializer} and {reinitializer} modifiers, directly or indirectly.
     */
    modifier onlyInitializing() {
        _checkInitializing();
        _;
    }

    /**
     * @dev Reverts if the contract is not in an initializing state. See {onlyInitializing}.
     */
    function _checkInitializing() internal view virtual {
        if (!_isInitializing()) {
            revert NotInitializing();
        }
    }

    /**
     * @dev Locks the contract, preventing any future reinitialization. This cannot be part of an initializer call.
     * Calling this in the constructor of a contract will prevent that contract from being initialized or reinitialized
     * to any version. It is recommended to use this to lock implementation contracts that are designed to be called
     * through proxies.
     *
     * Emits an {Initialized} event the first time it is successfully executed.
     */
    function _disableInitializers() internal virtual {
        // solhint-disable-next-line var-name-mixedcase
        InitializableStorage storage $ = _getInitializableStorage();

        if ($._initializing) {
            revert InvalidInitialization();
        }
        if ($._initialized != type(uint64).max) {
            $._initialized = type(uint64).max;
            emit Initialized(type(uint64).max);
        }
    }

    /**
     * @dev Returns the highest version that has been initialized. See {reinitializer}.
     */
    function _getInitializedVersion() internal view returns (uint64) {
        return _getInitializableStorage()._initialized;
    }

    /**
     * @dev Returns `true` if the contract is currently initializing. See {onlyInitializing}.
     */
    function _isInitializing() internal view returns (bool) {
        return _getInitializableStorage()._initializing;
    }

    /**
     * @dev Pointer to storage slot. Allows integrators to override it with a custom storage location.
     *
     * NOTE: Consider following the ERC-7201 formula to derive storage locations.
     */
    function _initializableStorageSlot() internal pure virtual returns (bytes32) {
        return INITIALIZABLE_STORAGE;
    }

    /**
     * @dev Returns a pointer to the storage namespace.
     */
    // solhint-disable-next-line var-name-mixedcase
    function _getInitializableStorage() private pure returns (InitializableStorage storage $) {
        bytes32 slot = _initializableStorageSlot();
        assembly {
            $.slot := slot
        }
    }
}

// File: lib/openzeppelin-contracts-upgradeable/contracts/utils/ContextUpgradeable.sol
// SPDX-License: MIT
// OpenZeppelin Contracts (last updated v5.0.1) (utils/Context.sol)

pragma solidity ^0.8.20;


/**
 * @dev Provides information about the current execution context, including the
 * sender of the transaction and its data. While these are generally available
 * via msg.sender and msg.data, they should not be accessed in such a direct
 * manner, since when dealing with meta-transactions the account sending and
 * paying for execution may not be the actual sender (as far as an application
 * is concerned).
 *
 * This contract is only required for intermediate, library-like contracts.
 */
abstract contract ContextUpgradeable is Initializable {
    function __Context_init() internal onlyInitializing {
    }

    function __Context_init_unchained() internal onlyInitializing {
    }
    function _msgSender() internal view virtual returns (address) {
        return msg.sender;
    }

    function _msgData() internal view virtual returns (bytes calldata) {
        return msg.data;
    }

    function _contextSuffixLength() internal view virtual returns (uint256) {
        return 0;
    }
}

// File: lib/openzeppelin-contracts/contracts/interfaces/draft-IERC6093.sol
// SPDX-License: MIT
// OpenZeppelin Contracts (last updated v5.5.0) (interfaces/draft-IERC6093.sol)

pragma solidity >=0.8.4;

/**
 * @dev Standard ERC-20 Errors
 * Interface of the https://eips.ethereum.org/EIPS/eip-6093[ERC-6093] custom errors for ERC-20 tokens.
 */
interface IERC20Errors {
    /**
     * @dev Indicates an error related to the current `balance` of a `sender`. Used in transfers.
     * @param sender Address whose tokens are being transferred.
     * @param balance Current balance for the interacting account.
     * @param needed Minimum amount required to perform a transfer.
     */
    error ERC20InsufficientBalance(address sender, uint256 balance, uint256 needed);

    /**
     * @dev Indicates a failure with the token `sender`. Used in transfers.
     * @param sender Address whose tokens are being transferred.
     */
    error ERC20InvalidSender(address sender);

    /**
     * @dev Indicates a failure with the token `receiver`. Used in transfers.
     * @param receiver Address to which tokens are being transferred.
     */
    error ERC20InvalidReceiver(address receiver);

    /**
     * @dev Indicates a failure with the `spender`’s `allowance`. Used in transfers.
     * @param spender Address that may be allowed to operate on tokens without being their owner.
     * @param allowance Amount of tokens a `spender` is allowed to operate with.
     * @param needed Minimum amount required to perform a transfer.
     */
    error ERC20InsufficientAllowance(address spender, uint256 allowance, uint256 needed);

    /**
     * @dev Indicates a failure with the `approver` of a token to be approved. Used in approvals.
     * @param approver Address initiating an approval operation.
     */
    error ERC20InvalidApprover(address approver);

    /**
     * @dev Indicates a failure with the `spender` to be approved. Used in approvals.
     * @param spender Address that may be allowed to operate on tokens without being their owner.
     */
    error ERC20InvalidSpender(address spender);
}

/**
 * @dev Standard ERC-721 Errors
 * Interface of the https://eips.ethereum.org/EIPS/eip-6093[ERC-6093] custom errors for ERC-721 tokens.
 */
interface IERC721Errors {
    /**
     * @dev Indicates that an address can't be an owner. For example, `address(0)` is a forbidden owner in ERC-721.
     * Used in balance queries.
     * @param owner Address of the current owner of a token.
     */
    error ERC721InvalidOwner(address owner);

    /**
     * @dev Indicates a `tokenId` whose `owner` is the zero address.
     * @param tokenId Identifier number of a token.
     */
    error ERC721NonexistentToken(uint256 tokenId);

    /**
     * @dev Indicates an error related to the ownership over a particular token. Used in transfers.
     * @param sender Address whose tokens are being transferred.
     * @param tokenId Identifier number of a token.
     * @param owner Address of the current owner of a token.
     */
    error ERC721IncorrectOwner(address sender, uint256 tokenId, address owner);

    /**
     * @dev Indicates a failure with the token `sender`. Used in transfers.
     * @param sender Address whose tokens are being transferred.
     */
    error ERC721InvalidSender(address sender);

    /**
     * @dev Indicates a failure with the token `receiver`. Used in transfers.
     * @param receiver Address to which tokens are being transferred.
     */
    error ERC721InvalidReceiver(address receiver);

    /**
     * @dev Indicates a failure with the `operator`’s approval. Used in transfers.
     * @param operator Address that may be allowed to operate on tokens without being their owner.
     * @param tokenId Identifier number of a token.
     */
    error ERC721InsufficientApproval(address operator, uint256 tokenId);

    /**
     * @dev Indicates a failure with the `approver` of a token to be approved. Used in approvals.
     * @param approver Address initiating an approval operation.
     */
    error ERC721InvalidApprover(address approver);

    /**
     * @dev Indicates a failure with the `operator` to be approved. Used in approvals.
     * @param operator Address that may be allowed to operate on tokens without being their owner.
     */
    error ERC721InvalidOperator(address operator);
}

/**
 * @dev Standard ERC-1155 Errors
 * Interface of the https://eips.ethereum.org/EIPS/eip-6093[ERC-6093] custom errors for ERC-1155 tokens.
 */
interface IERC1155Errors {
    /**
     * @dev Indicates an error related to the current `balance` of a `sender`. Used in transfers.
     * @param sender Address whose tokens are being transferred.
     * @param balance Current balance for the interacting account.
     * @param needed Minimum amount required to perform a transfer.
     * @param tokenId Identifier number of a token.
     */
    error ERC1155InsufficientBalance(address sender, uint256 balance, uint256 needed, uint256 tokenId);

    /**
     * @dev Indicates a failure with the token `sender`. Used in transfers.
     * @param sender Address whose tokens are being transferred.
     */
    error ERC1155InvalidSender(address sender);

    /**
     * @dev Indicates a failure with the token `receiver`. Used in transfers.
     * @param receiver Address to which tokens are being transferred.
     */
    error ERC1155InvalidReceiver(address receiver);

    /**
     * @dev Indicates a failure with the `operator`’s approval. Used in transfers.
     * @param operator Address that may be allowed to operate on tokens without being their owner.
     * @param owner Address of the current owner of a token.
     */
    error ERC1155MissingApprovalForAll(address operator, address owner);

    /**
     * @dev Indicates a failure with the `approver` of a token to be approved. Used in approvals.
     * @param approver Address initiating an approval operation.
     */
    error ERC1155InvalidApprover(address approver);

    /**
     * @dev Indicates a failure with the `operator` to be approved. Used in approvals.
     * @param operator Address that may be allowed to operate on tokens without being their owner.
     */
    error ERC1155InvalidOperator(address operator);

    /**
     * @dev Indicates an array length mismatch between ids and values in a safeBatchTransferFrom operation.
     * Used in batch transfers.
     * @param idsLength Length of the array of token identifiers
     * @param valuesLength Length of the array of token amounts
     */
    error ERC1155InvalidArrayLength(uint256 idsLength, uint256 valuesLength);
}

// File: lib/openzeppelin-contracts-upgradeable/contracts/token/ERC20/ERC20Upgradeable.sol
// SPDX-License: MIT
// OpenZeppelin Contracts (last updated v5.5.0) (token/ERC20/ERC20.sol)

pragma solidity ^0.8.20;







/**
 * @dev Implementation of the {IERC20} interface.
 *
 * This implementation is agnostic to the way tokens are created. This means
 * that a supply mechanism has to be added in a derived contract using {_mint}.
 *
 * TIP: For a detailed writeup see our guide
 * https://forum.openzeppelin.com/t/how-to-implement-erc20-supply-mechanisms/226[How
 * to implement supply mechanisms].
 *
 * The default value of {decimals} is 18. To change this, you should override
 * this function so it returns a different value.
 *
 * We have followed general OpenZeppelin Contracts guidelines: functions revert
 * instead returning `false` on failure. This behavior is nonetheless
 * conventional and does not conflict with the expectations of ERC-20
 * applications.
 */
abstract contract ERC20Upgradeable is Initializable, ContextUpgradeable, IERC20, IERC20Metadata, IERC20Errors {
    /// @custom:storage-location erc7201:openzeppelin.storage.ERC20
    struct ERC20Storage {
        mapping(address account => uint256) _balances;

        mapping(address account => mapping(address spender => uint256)) _allowances;

        uint256 _totalSupply;

        string _name;
        string _symbol;
    }

    // keccak256(abi.encode(uint256(keccak256("openzeppelin.storage.ERC20")) - 1)) & ~bytes32(uint256(0xff))
    bytes32 private constant ERC20StorageLocation = 0x52c63247e1f47db19d5ce0460030c497f067ca4cebf71ba98eeadabe20bace00;

    function _getERC20Storage() private pure returns (ERC20Storage storage $) {
        assembly {
            $.slot := ERC20StorageLocation
        }
    }

    /**
     * @dev Sets the values for {name} and {symbol}.
     *
     * Both values are immutable: they can only be set once during construction.
     */
    function __ERC20_init(string memory name_, string memory symbol_) internal onlyInitializing {
        __ERC20_init_unchained(name_, symbol_);
    }

    function __ERC20_init_unchained(string memory name_, string memory symbol_) internal onlyInitializing {
        ERC20Storage storage $ = _getERC20Storage();
        $._name = name_;
        $._symbol = symbol_;
    }

    /**
     * @dev Returns the name of the token.
     */
    function name() public view virtual returns (string memory) {
        ERC20Storage storage $ = _getERC20Storage();
        return $._name;
    }

    /**
     * @dev Returns the symbol of the token, usually a shorter version of the
     * name.
     */
    function symbol() public view virtual returns (string memory) {
        ERC20Storage storage $ = _getERC20Storage();
        return $._symbol;
    }

    /**
     * @dev Returns the number of decimals used to get its user representation.
     * For example, if `decimals` equals `2`, a balance of `505` tokens should
     * be displayed to a user as `5.05` (`505 / 10 ** 2`).
     *
     * Tokens usually opt for a value of 18, imitating the relationship between
     * Ether and Wei. This is the default value returned by this function, unless
     * it's overridden.
     *
     * NOTE: This information is only used for _display_ purposes: it in
     * no way affects any of the arithmetic of the contract, including
     * {IERC20-balanceOf} and {IERC20-transfer}.
     */
    function decimals() public view virtual returns (uint8) {
        return 18;
    }

    /// @inheritdoc IERC20
    function totalSupply() public view virtual returns (uint256) {
        ERC20Storage storage $ = _getERC20Storage();
        return $._totalSupply;
    }

    /// @inheritdoc IERC20
    function balanceOf(address account) public view virtual returns (uint256) {
        ERC20Storage storage $ = _getERC20Storage();
        return $._balances[account];
    }

    /**
     * @dev See {IERC20-transfer}.
     *
     * Requirements:
     *
     * - `to` cannot be the zero address.
     * - the caller must have a balance of at least `value`.
     */
    function transfer(address to, uint256 value) public virtual returns (bool) {
        address owner = _msgSender();
        _transfer(owner, to, value);
        return true;
    }

    /// @inheritdoc IERC20
    function allowance(address owner, address spender) public view virtual returns (uint256) {
        ERC20Storage storage $ = _getERC20Storage();
        return $._allowances[owner][spender];
    }

    /**
     * @dev See {IERC20-approve}.
     *
     * NOTE: If `value` is the maximum `uint256`, the allowance is not updated on
     * `transferFrom`. This is semantically equivalent to an infinite approval.
     *
     * Requirements:
     *
     * - `spender` cannot be the zero address.
     */
    function approve(address spender, uint256 value) public virtual returns (bool) {
        address owner = _msgSender();
        _approve(owner, spender, value);
        return true;
    }

    /**
     * @dev See {IERC20-transferFrom}.
     *
     * Skips emitting an {Approval} event indicating an allowance update. This is not
     * required by the ERC. See {xref-ERC20-_approve-address-address-uint256-bool-}[_approve].
     *
     * NOTE: Does not update the allowance if the current allowance
     * is the maximum `uint256`.
     *
     * Requirements:
     *
     * - `from` and `to` cannot be the zero address.
     * - `from` must have a balance of at least `value`.
     * - the caller must have allowance for ``from``'s tokens of at least
     * `value`.
     */
    function transferFrom(address from, address to, uint256 value) public virtual returns (bool) {
        address spender = _msgSender();
        _spendAllowance(from, spender, value);
        _transfer(from, to, value);
        return true;
    }

    /**
     * @dev Moves a `value` amount of tokens from `from` to `to`.
     *
     * This internal function is equivalent to {transfer}, and can be used to
     * e.g. implement automatic token fees, slashing mechanisms, etc.
     *
     * Emits a {Transfer} event.
     *
     * NOTE: This function is not virtual, {_update} should be overridden instead.
     */
    function _transfer(address from, address to, uint256 value) internal {
        if (from == address(0)) {
            revert ERC20InvalidSender(address(0));
        }
        if (to == address(0)) {
            revert ERC20InvalidReceiver(address(0));
        }
        _update(from, to, value);
    }

    /**
     * @dev Transfers a `value` amount of tokens from `from` to `to`, or alternatively mints (or burns) if `from`
     * (or `to`) is the zero address. All customizations to transfers, mints, and burns should be done by overriding
     * this function.
     *
     * Emits a {Transfer} event.
     */
    function _update(address from, address to, uint256 value) internal virtual {
        ERC20Storage storage $ = _getERC20Storage();
        if (from == address(0)) {
            // Overflow check required: The rest of the code assumes that totalSupply never overflows
            $._totalSupply += value;
        } else {
            uint256 fromBalance = $._balances[from];
            if (fromBalance < value) {
                revert ERC20InsufficientBalance(from, fromBalance, value);
            }
            unchecked {
                // Overflow not possible: value <= fromBalance <= totalSupply.
                $._balances[from] = fromBalance - value;
            }
        }

        if (to == address(0)) {
            unchecked {
                // Overflow not possible: value <= totalSupply or value <= fromBalance <= totalSupply.
                $._totalSupply -= value;
            }
        } else {
            unchecked {
                // Overflow not possible: balance + value is at most totalSupply, which we know fits into a uint256.
                $._balances[to] += value;
            }
        }

        emit Transfer(from, to, value);
    }

    /**
     * @dev Creates a `value` amount of tokens and assigns them to `account`, by transferring it from address(0).
     * Relies on the `_update` mechanism
     *
     * Emits a {Transfer} event with `from` set to the zero address.
     *
     * NOTE: This function is not virtual, {_update} should be overridden instead.
     */
    function _mint(address account, uint256 value) internal {
        if (account == address(0)) {
            revert ERC20InvalidReceiver(address(0));
        }
        _update(address(0), account, value);
    }

    /**
     * @dev Destroys a `value` amount of tokens from `account`, lowering the total supply.
     * Relies on the `_update` mechanism.
     *
     * Emits a {Transfer} event with `to` set to the zero address.
     *
     * NOTE: This function is not virtual, {_update} should be overridden instead
     */
    function _burn(address account, uint256 value) internal {
        if (account == address(0)) {
            revert ERC20InvalidSender(address(0));
        }
        _update(account, address(0), value);
    }

    /**
     * @dev Sets `value` as the allowance of `spender` over the `owner`'s tokens.
     *
     * This internal function is equivalent to `approve`, and can be used to
     * e.g. set automatic allowances for certain subsystems, etc.
     *
     * Emits an {Approval} event.
     *
     * Requirements:
     *
     * - `owner` cannot be the zero address.
     * - `spender` cannot be the zero address.
     *
     * Overrides to this logic should be done to the variant with an additional `bool emitEvent` argument.
     */
    function _approve(address owner, address spender, uint256 value) internal {
        _approve(owner, spender, value, true);
    }

    /**
     * @dev Variant of {_approve} with an optional flag to enable or disable the {Approval} event.
     *
     * By default (when calling {_approve}) the flag is set to true. On the other hand, approval changes made by
     * `_spendAllowance` during the `transferFrom` operation sets the flag to false. This saves gas by not emitting any
     * `Approval` event during `transferFrom` operations.
     *
     * Anyone who wishes to continue emitting `Approval` events on the `transferFrom` operation can force the flag to
     * true using the following override:
     *
     * ```solidity
     * function _approve(address owner, address spender, uint256 value, bool) internal virtual override {
     *     super._approve(owner, spender, value, true);
     * }
     * ```
     *
     * Requirements are the same as {_approve}.
     */
    function _approve(address owner, address spender, uint256 value, bool emitEvent) internal virtual {
        ERC20Storage storage $ = _getERC20Storage();
        if (owner == address(0)) {
            revert ERC20InvalidApprover(address(0));
        }
        if (spender == address(0)) {
            revert ERC20InvalidSpender(address(0));
        }
        $._allowances[owner][spender] = value;
        if (emitEvent) {
            emit Approval(owner, spender, value);
        }
    }

    /**
     * @dev Updates `owner`'s allowance for `spender` based on spent `value`.
     *
     * Does not update the allowance value in case of infinite allowance.
     * Revert if not enough allowance is available.
     *
     * Does not emit an {Approval} event.
     */
    function _spendAllowance(address owner, address spender, uint256 value) internal virtual {
        uint256 currentAllowance = allowance(owner, spender);
        if (currentAllowance < type(uint256).max) {
            if (currentAllowance < value) {
                revert ERC20InsufficientAllowance(spender, currentAllowance, value);
            }
            unchecked {
                _approve(owner, spender, currentAllowance - value, false);
            }
        }
    }
}

// File: lib/openzeppelin-contracts-upgradeable/contracts/access/OwnableUpgradeable.sol
// SPDX-License: MIT
// OpenZeppelin Contracts (last updated v5.0.0) (access/Ownable.sol)

pragma solidity ^0.8.20;




/**
 * @dev Contract module which provides a basic access control mechanism, where
 * there is an account (an owner) that can be granted exclusive access to
 * specific functions.
 *
 * The initial owner is set to the address provided by the deployer. This can
 * later be changed with {transferOwnership}.
 *
 * This module is used through inheritance. It will make available the modifier
 * `onlyOwner`, which can be applied to your functions to restrict their use to
 * the owner.
 */
abstract contract OwnableUpgradeable is Initializable, ContextUpgradeable {
    /// @custom:storage-location erc7201:openzeppelin.storage.Ownable
    struct OwnableStorage {
        address _owner;
    }

    // keccak256(abi.encode(uint256(keccak256("openzeppelin.storage.Ownable")) - 1)) & ~bytes32(uint256(0xff))
    bytes32 private constant OwnableStorageLocation = 0x9016d09d72d40fdae2fd8ceac6b6234c7706214fd39c1cd1e609a0528c199300;

    function _getOwnableStorage() private pure returns (OwnableStorage storage $) {
        assembly {
            $.slot := OwnableStorageLocation
        }
    }

    /**
     * @dev The caller account is not authorized to perform an operation.
     */
    error OwnableUnauthorizedAccount(address account);

    /**
     * @dev The owner is not a valid owner account. (eg. `address(0)`)
     */
    error OwnableInvalidOwner(address owner);

    event OwnershipTransferred(address indexed previousOwner, address indexed newOwner);

    /**
     * @dev Initializes the contract setting the address provided by the deployer as the initial owner.
     */
    function __Ownable_init(address initialOwner) internal onlyInitializing {
        __Ownable_init_unchained(initialOwner);
    }

    function __Ownable_init_unchained(address initialOwner) internal onlyInitializing {
        if (initialOwner == address(0)) {
            revert OwnableInvalidOwner(address(0));
        }
        _transferOwnership(initialOwner);
    }

    /**
     * @dev Throws if called by any account other than the owner.
     */
    modifier onlyOwner() {
        _checkOwner();
        _;
    }

    /**
     * @dev Returns the address of the current owner.
     */
    function owner() public view virtual returns (address) {
        OwnableStorage storage $ = _getOwnableStorage();
        return $._owner;
    }

    /**
     * @dev Throws if the sender is not the owner.
     */
    function _checkOwner() internal view virtual {
        if (owner() != _msgSender()) {
            revert OwnableUnauthorizedAccount(_msgSender());
        }
    }

    /**
     * @dev Leaves the contract without owner. It will not be possible to call
     * `onlyOwner` functions. Can only be called by the current owner.
     *
     * NOTE: Renouncing ownership will leave the contract without an owner,
     * thereby disabling any functionality that is only available to the owner.
     */
    function renounceOwnership() public virtual onlyOwner {
        _transferOwnership(address(0));
    }

    /**
     * @dev Transfers ownership of the contract to a new account (`newOwner`).
     * Can only be called by the current owner.
     */
    function transferOwnership(address newOwner) public virtual onlyOwner {
        if (newOwner == address(0)) {
            revert OwnableInvalidOwner(address(0));
        }
        _transferOwnership(newOwner);
    }

    /**
     * @dev Transfers ownership of the contract to a new account (`newOwner`).
     * Internal function without access restriction.
     */
    function _transferOwnership(address newOwner) internal virtual {
        OwnableStorage storage $ = _getOwnableStorage();
        address oldOwner = $._owner;
        $._owner = newOwner;
        emit OwnershipTransferred(oldOwner, newOwner);
    }
}

// File: lib/openzeppelin-contracts/contracts/interfaces/draft-IERC1822.sol
// SPDX-License: MIT
// OpenZeppelin Contracts (last updated v5.4.0) (interfaces/draft-IERC1822.sol)

pragma solidity >=0.4.16;

/**
 * @dev ERC-1822: Universal Upgradeable Proxy Standard (UUPS) documents a method for upgradeability through a simplified
 * proxy whose upgrades are fully controlled by the current implementation.
 */
interface IERC1822Proxiable {
    /**
     * @dev Returns the storage slot that the proxiable contract assumes is being used to store the implementation
     * address.
     *
     * IMPORTANT: A proxy pointing at a proxiable contract should not be considered proxiable itself, because this risks
     * bricking a proxy that upgrades to it, by delegating to itself until out of gas. Thus it is critical that this
     * function revert if invoked through a proxy.
     */
    function proxiableUUID() external view returns (bytes32);
}

// File: lib/openzeppelin-contracts/contracts/proxy/beacon/IBeacon.sol
// SPDX-License: MIT
// OpenZeppelin Contracts (last updated v5.4.0) (proxy/beacon/IBeacon.sol)

pragma solidity >=0.4.16;

/**
 * @dev This is the interface that {BeaconProxy} expects of its beacon.
 */
interface IBeacon {
    /**
     * @dev Must return an address that can be used as a delegate call target.
     *
     * {UpgradeableBeacon} will check that this address is a contract.
     */
    function implementation() external view returns (address);
}

// File: lib/openzeppelin-contracts/contracts/interfaces/IERC1967.sol
// SPDX-License: MIT
// OpenZeppelin Contracts (last updated v5.4.0) (interfaces/IERC1967.sol)

pragma solidity >=0.4.11;

/**
 * @dev ERC-1967: Proxy Storage Slots. This interface contains the events defined in the ERC.
 */
interface IERC1967 {
    /**
     * @dev Emitted when the implementation is upgraded.
     */
    event Upgraded(address indexed implementation);

    /**
     * @dev Emitted when the admin account has changed.
     */
    event AdminChanged(address previousAdmin, address newAdmin);

    /**
     * @dev Emitted when the beacon is changed.
     */
    event BeaconUpgraded(address indexed beacon);
}

// File: lib/openzeppelin-contracts/contracts/utils/Errors.sol
// SPDX-License: MIT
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

// File: lib/openzeppelin-contracts/contracts/utils/LowLevelCall.sol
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

// File: lib/openzeppelin-contracts/contracts/utils/Address.sol
// SPDX-License: MIT
// OpenZeppelin Contracts (last updated v5.5.0) (utils/Address.sol)

pragma solidity ^0.8.20;




/**
 * @dev Collection of functions related to the address type
 */
library Address {
    /**
     * @dev There's no code at `target` (it is not a contract).
     */
    error AddressEmptyCode(address target);

    /**
     * @dev Replacement for Solidity's `transfer`: sends `amount` wei to
     * `recipient`, forwarding all available gas and reverting on errors.
     *
     * https://eips.ethereum.org/EIPS/eip-1884[EIP1884] increases the gas cost
     * of certain opcodes, possibly making contracts go over the 2300 gas limit
     * imposed by `transfer`, making them unable to receive funds via
     * `transfer`. {sendValue} removes this limitation.
     *
     * https://consensys.net/diligence/blog/2019/09/stop-using-soliditys-transfer-now/[Learn more].
     *
     * IMPORTANT: because control is transferred to `recipient`, care must be
     * taken to not create reentrancy vulnerabilities. Consider using
     * {ReentrancyGuard} or the
     * https://solidity.readthedocs.io/en/v0.8.20/security-considerations.html#use-the-checks-effects-interactions-pattern[checks-effects-interactions pattern].
     */
    function sendValue(address payable recipient, uint256 amount) internal {
        if (address(this).balance < amount) {
            revert Errors.InsufficientBalance(address(this).balance, amount);
        }
        if (LowLevelCall.callNoReturn(recipient, amount, "")) {
            // call successful, nothing to do
            return;
        } else if (LowLevelCall.returnDataSize() > 0) {
            LowLevelCall.bubbleRevert();
        } else {
            revert Errors.FailedCall();
        }
    }

    /**
     * @dev Performs a Solidity function call using a low level `call`. A
     * plain `call` is an unsafe replacement for a function call: use this
     * function instead.
     *
     * If `target` reverts with a revert reason or custom error, it is bubbled
     * up by this function (like regular Solidity function calls). However, if
     * the call reverted with no returned reason, this function reverts with a
     * {Errors.FailedCall} error.
     *
     * Returns the raw returned data. To convert to the expected return value,
     * use https://solidity.readthedocs.io/en/latest/units-and-global-variables.html?highlight=abi.decode#abi-encoding-and-decoding-functions[`abi.decode`].
     *
     * Requirements:
     *
     * - `target` must be a contract.
     * - calling `target` with `data` must not revert.
     */
    function functionCall(address target, bytes memory data) internal returns (bytes memory) {
        return functionCallWithValue(target, data, 0);
    }

    /**
     * @dev Same as {xref-Address-functionCall-address-bytes-}[`functionCall`],
     * but also transferring `value` wei to `target`.
     *
     * Requirements:
     *
     * - the calling contract must have an ETH balance of at least `value`.
     * - the called Solidity function must be `payable`.
     */
    function functionCallWithValue(address target, bytes memory data, uint256 value) internal returns (bytes memory) {
        if (address(this).balance < value) {
            revert Errors.InsufficientBalance(address(this).balance, value);
        }
        bool success = LowLevelCall.callNoReturn(target, value, data);
        if (success && (LowLevelCall.returnDataSize() > 0 || target.code.length > 0)) {
            return LowLevelCall.returnData();
        } else if (success) {
            revert AddressEmptyCode(target);
        } else if (LowLevelCall.returnDataSize() > 0) {
            LowLevelCall.bubbleRevert();
        } else {
            revert Errors.FailedCall();
        }
    }

    /**
     * @dev Same as {xref-Address-functionCall-address-bytes-}[`functionCall`],
     * but performing a static call.
     */
    function functionStaticCall(address target, bytes memory data) internal view returns (bytes memory) {
        bool success = LowLevelCall.staticcallNoReturn(target, data);
        if (success && (LowLevelCall.returnDataSize() > 0 || target.code.length > 0)) {
            return LowLevelCall.returnData();
        } else if (success) {
            revert AddressEmptyCode(target);
        } else if (LowLevelCall.returnDataSize() > 0) {
            LowLevelCall.bubbleRevert();
        } else {
            revert Errors.FailedCall();
        }
    }

    /**
     * @dev Same as {xref-Address-functionCall-address-bytes-}[`functionCall`],
     * but performing a delegate call.
     */
    function functionDelegateCall(address target, bytes memory data) internal returns (bytes memory) {
        bool success = LowLevelCall.delegatecallNoReturn(target, data);
        if (success && (LowLevelCall.returnDataSize() > 0 || target.code.length > 0)) {
            return LowLevelCall.returnData();
        } else if (success) {
            revert AddressEmptyCode(target);
        } else if (LowLevelCall.returnDataSize() > 0) {
            LowLevelCall.bubbleRevert();
        } else {
            revert Errors.FailedCall();
        }
    }

    /**
     * @dev Tool to verify that a low level call to smart-contract was successful, and reverts if the target
     * was not a contract or bubbling up the revert reason (falling back to {Errors.FailedCall}) in case
     * of an unsuccessful call.
     *
     * NOTE: This function is DEPRECATED and may be removed in the next major release.
     */
    function verifyCallResultFromTarget(
        address target,
        bool success,
        bytes memory returndata
    ) internal view returns (bytes memory) {
        // only check if target is a contract if the call was successful and the return data is empty
        // otherwise we already know that it was a contract
        if (success && (returndata.length > 0 || target.code.length > 0)) {
            return returndata;
        } else if (success) {
            revert AddressEmptyCode(target);
        } else if (returndata.length > 0) {
            LowLevelCall.bubbleRevert(returndata);
        } else {
            revert Errors.FailedCall();
        }
    }

    /**
     * @dev Tool to verify that a low level call was successful, and reverts if it wasn't, either by bubbling the
     * revert reason or with a default {Errors.FailedCall} error.
     */
    function verifyCallResult(bool success, bytes memory returndata) internal pure returns (bytes memory) {
        if (success) {
            return returndata;
        } else if (returndata.length > 0) {
            LowLevelCall.bubbleRevert(returndata);
        } else {
            revert Errors.FailedCall();
        }
    }
}

// File: lib/openzeppelin-contracts/contracts/utils/StorageSlot.sol
// SPDX-License: MIT
// OpenZeppelin Contracts (last updated v5.1.0) (utils/StorageSlot.sol)
// This file was procedurally generated from scripts/generate/templates/StorageSlot.js.

pragma solidity ^0.8.20;

/**
 * @dev Library for reading and writing primitive types to specific storage slots.
 *
 * Storage slots are often used to avoid storage conflict when dealing with upgradeable contracts.
 * This library helps with reading and writing to such slots without the need for inline assembly.
 *
 * The functions in this library return Slot structs that contain a `value` member that can be used to read or write.
 *
 * Example usage to set ERC-1967 implementation slot:
 * ```solidity
 * contract ERC1967 {
 *     // Define the slot. Alternatively, use the SlotDerivation library to derive the slot.
 *     bytes32 internal constant _IMPLEMENTATION_SLOT = 0x360894a13ba1a3210667c828492db98dca3e2076cc3735a920a3ca505d382bbc;
 *
 *     function _getImplementation() internal view returns (address) {
 *         return StorageSlot.getAddressSlot(_IMPLEMENTATION_SLOT).value;
 *     }
 *
 *     function _setImplementation(address newImplementation) internal {
 *         require(newImplementation.code.length > 0);
 *         StorageSlot.getAddressSlot(_IMPLEMENTATION_SLOT).value = newImplementation;
 *     }
 * }
 * ```
 *
 * TIP: Consider using this library along with {SlotDerivation}.
 */
library StorageSlot {
    struct AddressSlot {
        address value;
    }

    struct BooleanSlot {
        bool value;
    }

    struct Bytes32Slot {
        bytes32 value;
    }

    struct Uint256Slot {
        uint256 value;
    }

    struct Int256Slot {
        int256 value;
    }

    struct StringSlot {
        string value;
    }

    struct BytesSlot {
        bytes value;
    }

    /**
     * @dev Returns an `AddressSlot` with member `value` located at `slot`.
     */
    function getAddressSlot(bytes32 slot) internal pure returns (AddressSlot storage r) {
        assembly ("memory-safe") {
            r.slot := slot
        }
    }

    /**
     * @dev Returns a `BooleanSlot` with member `value` located at `slot`.
     */
    function getBooleanSlot(bytes32 slot) internal pure returns (BooleanSlot storage r) {
        assembly ("memory-safe") {
            r.slot := slot
        }
    }

    /**
     * @dev Returns a `Bytes32Slot` with member `value` located at `slot`.
     */
    function getBytes32Slot(bytes32 slot) internal pure returns (Bytes32Slot storage r) {
        assembly ("memory-safe") {
            r.slot := slot
        }
    }

    /**
     * @dev Returns a `Uint256Slot` with member `value` located at `slot`.
     */
    function getUint256Slot(bytes32 slot) internal pure returns (Uint256Slot storage r) {
        assembly ("memory-safe") {
            r.slot := slot
        }
    }

    /**
     * @dev Returns a `Int256Slot` with member `value` located at `slot`.
     */
    function getInt256Slot(bytes32 slot) internal pure returns (Int256Slot storage r) {
        assembly ("memory-safe") {
            r.slot := slot
        }
    }

    /**
     * @dev Returns a `StringSlot` with member `value` located at `slot`.
     */
    function getStringSlot(bytes32 slot) internal pure returns (StringSlot storage r) {
        assembly ("memory-safe") {
            r.slot := slot
        }
    }

    /**
     * @dev Returns an `StringSlot` representation of the string storage pointer `store`.
     */
    function getStringSlot(string storage store) internal pure returns (StringSlot storage r) {
        assembly ("memory-safe") {
            r.slot := store.slot
        }
    }

    /**
     * @dev Returns a `BytesSlot` with member `value` located at `slot`.
     */
    function getBytesSlot(bytes32 slot) internal pure returns (BytesSlot storage r) {
        assembly ("memory-safe") {
            r.slot := slot
        }
    }

    /**
     * @dev Returns an `BytesSlot` representation of the bytes storage pointer `store`.
     */
    function getBytesSlot(bytes storage store) internal pure returns (BytesSlot storage r) {
        assembly ("memory-safe") {
            r.slot := store.slot
        }
    }
}

// File: lib/openzeppelin-contracts/contracts/proxy/ERC1967/ERC1967Utils.sol
// SPDX-License: MIT
// OpenZeppelin Contracts (last updated v5.6.0) (proxy/ERC1967/ERC1967Utils.sol)

pragma solidity ^0.8.21;






/**
 * @dev This library provides getters and event emitting update functions for
 * https://eips.ethereum.org/EIPS/eip-1967[ERC-1967] slots.
 */
library ERC1967Utils {
    /**
     * @dev Storage slot with the address of the current implementation.
     * This is the keccak-256 hash of "eip1967.proxy.implementation" subtracted by 1.
     */
    // solhint-disable-next-line private-vars-leading-underscore
    bytes32 internal constant IMPLEMENTATION_SLOT = 0x360894a13ba1a3210667c828492db98dca3e2076cc3735a920a3ca505d382bbc;

    /**
     * @dev The `implementation` of the proxy is invalid.
     */
    error ERC1967InvalidImplementation(address implementation);

    /**
     * @dev The `admin` of the proxy is invalid.
     */
    error ERC1967InvalidAdmin(address admin);

    /**
     * @dev The `beacon` of the proxy is invalid.
     */
    error ERC1967InvalidBeacon(address beacon);

    /**
     * @dev An upgrade function sees `msg.value > 0` that may be lost.
     */
    error ERC1967NonPayable();

    /**
     * @dev Returns the current implementation address.
     */
    function getImplementation() internal view returns (address) {
        return StorageSlot.getAddressSlot(IMPLEMENTATION_SLOT).value;
    }

    /**
     * @dev Stores a new address in the ERC-1967 implementation slot.
     */
    function _setImplementation(address newImplementation) private {
        if (newImplementation.code.length == 0) {
            revert ERC1967InvalidImplementation(newImplementation);
        }
        StorageSlot.getAddressSlot(IMPLEMENTATION_SLOT).value = newImplementation;
    }

    /**
     * @dev Performs implementation upgrade with additional setup call if data is nonempty.
     * This function is payable only if the setup call is performed, otherwise `msg.value` is rejected
     * to avoid stuck value in the contract.
     *
     * Emits an {IERC1967-Upgraded} event.
     */
    function upgradeToAndCall(address newImplementation, bytes memory data) internal {
        _setImplementation(newImplementation);
        emit IERC1967.Upgraded(newImplementation);

        if (data.length > 0) {
            Address.functionDelegateCall(newImplementation, data);
        } else {
            _checkNonPayable();
        }
    }

    /**
     * @dev Storage slot with the admin of the contract.
     * This is the keccak-256 hash of "eip1967.proxy.admin" subtracted by 1.
     */
    // solhint-disable-next-line private-vars-leading-underscore
    bytes32 internal constant ADMIN_SLOT = 0xb53127684a568b3173ae13b9f8a6016e243e63b6e8ee1178d6a717850b5d6103;

    /**
     * @dev Returns the current admin.
     *
     * TIP: To get this value clients can read directly from the storage slot shown below (specified by ERC-1967) using
     * the https://ethereum.org/developers/docs/apis/json-rpc/#eth_getstorageat[`eth_getStorageAt`] RPC call.
     * `0xb53127684a568b3173ae13b9f8a6016e243e63b6e8ee1178d6a717850b5d6103`
     */
    function getAdmin() internal view returns (address) {
        return StorageSlot.getAddressSlot(ADMIN_SLOT).value;
    }

    /**
     * @dev Stores a new address in the ERC-1967 admin slot.
     */
    function _setAdmin(address newAdmin) private {
        if (newAdmin == address(0)) {
            revert ERC1967InvalidAdmin(address(0));
        }
        StorageSlot.getAddressSlot(ADMIN_SLOT).value = newAdmin;
    }

    /**
     * @dev Changes the admin of the proxy.
     *
     * Emits an {IERC1967-AdminChanged} event.
     */
    function changeAdmin(address newAdmin) internal {
        emit IERC1967.AdminChanged(getAdmin(), newAdmin);
        _setAdmin(newAdmin);
    }

    /**
     * @dev The storage slot of the UpgradeableBeacon contract which defines the implementation for this proxy.
     * This is the keccak-256 hash of "eip1967.proxy.beacon" subtracted by 1.
     */
    // solhint-disable-next-line private-vars-leading-underscore
    bytes32 internal constant BEACON_SLOT = 0xa3f0ad74e5423aebfd80d3ef4346578335a9a72aeaee59ff6cb3582b35133d50;

    /**
     * @dev Returns the current beacon.
     */
    function getBeacon() internal view returns (address) {
        return StorageSlot.getAddressSlot(BEACON_SLOT).value;
    }

    /**
     * @dev Stores a new beacon in the ERC-1967 beacon slot.
     */
    function _setBeacon(address newBeacon) private {
        if (newBeacon.code.length == 0) {
            revert ERC1967InvalidBeacon(newBeacon);
        }

        StorageSlot.getAddressSlot(BEACON_SLOT).value = newBeacon;

        address beaconImplementation = IBeacon(newBeacon).implementation();
        if (beaconImplementation.code.length == 0) {
            revert ERC1967InvalidImplementation(beaconImplementation);
        }
    }

    /**
     * @dev Change the beacon and trigger a setup call if data is nonempty.
     * This function is payable only if the setup call is performed, otherwise `msg.value` is rejected
     * to avoid stuck value in the contract.
     *
     * Emits an {IERC1967-BeaconUpgraded} event.
     *
     * CAUTION: Invoking this function has no effect on an instance of {BeaconProxy} since v5, since
     * it uses an immutable beacon without looking at the value of the ERC-1967 beacon slot for
     * efficiency.
     */
    function upgradeBeaconToAndCall(address newBeacon, bytes memory data) internal {
        _setBeacon(newBeacon);
        emit IERC1967.BeaconUpgraded(newBeacon);

        if (data.length > 0) {
            Address.functionDelegateCall(IBeacon(newBeacon).implementation(), data);
        } else {
            _checkNonPayable();
        }
    }

    /**
     * @dev Reverts if `msg.value` is not zero. It can be used to avoid `msg.value` stuck in the contract
     * if an upgrade doesn't perform an initialization call.
     */
    function _checkNonPayable() private {
        if (msg.value > 0) {
            revert ERC1967NonPayable();
        }
    }
}

// File: lib/openzeppelin-contracts/contracts/proxy/utils/UUPSUpgradeable.sol
// SPDX-License: MIT
// OpenZeppelin Contracts (last updated v5.5.0) (proxy/utils/UUPSUpgradeable.sol)

pragma solidity ^0.8.22;




/**
 * @dev An upgradeability mechanism designed for UUPS proxies. The functions included here can perform an upgrade of an
 * {ERC1967Proxy}, when this contract is set as the implementation behind such a proxy.
 *
 * A security mechanism ensures that an upgrade does not turn off upgradeability accidentally, although this risk is
 * reinstated if the upgrade retains upgradeability but removes the security mechanism, e.g. by replacing
 * `UUPSUpgradeable` with a custom implementation of upgrades.
 *
 * The {_authorizeUpgrade} function must be overridden to include access restriction to the upgrade mechanism.
 *
 * @custom:stateless
 */
abstract contract UUPSUpgradeable is IERC1822Proxiable {
    /// @custom:oz-upgrades-unsafe-allow state-variable-immutable
    address private immutable __self = address(this);

    /**
     * @dev The version of the upgrade interface of the contract. If this getter is missing, both `upgradeTo(address)`
     * and `upgradeToAndCall(address,bytes)` are present, and `upgradeTo` must be used if no function should be called,
     * while `upgradeToAndCall` will invoke the `receive` function if the second argument is the empty byte string.
     * If the getter returns `"5.0.0"`, only `upgradeToAndCall(address,bytes)` is present, and the second argument must
     * be the empty byte string if no function should be called, making it impossible to invoke the `receive` function
     * during an upgrade.
     */
    string public constant UPGRADE_INTERFACE_VERSION = "5.0.0";

    /**
     * @dev The call is from an unauthorized context.
     */
    error UUPSUnauthorizedCallContext();

    /**
     * @dev The storage `slot` is unsupported as a UUID.
     */
    error UUPSUnsupportedProxiableUUID(bytes32 slot);

    /**
     * @dev Check that the execution is being performed through a delegatecall call and that the execution context is
     * a proxy contract with an implementation (as defined in ERC-1967) pointing to self. This should only be the case
     * for UUPS and transparent proxies that are using the current contract as their implementation. Execution of a
     * function through ERC-1167 minimal proxies (clones) would not normally pass this test, but is not guaranteed to
     * fail.
     */
    modifier onlyProxy() {
        _checkProxy();
        _;
    }

    /**
     * @dev Check that the execution is not being performed through a delegate call. This allows a function to be
     * callable on the implementing contract but not through proxies.
     */
    modifier notDelegated() {
        _checkNotDelegated();
        _;
    }

    /**
     * @dev Implementation of the ERC-1822 {proxiableUUID} function. This returns the storage slot used by the
     * implementation. It is used to validate the implementation's compatibility when performing an upgrade.
     *
     * IMPORTANT: A proxy pointing at a proxiable contract should not be considered proxiable itself, because this risks
     * bricking a proxy that upgrades to it, by delegating to itself until out of gas. Thus it is critical that this
     * function revert if invoked through a proxy. This is guaranteed by the `notDelegated` modifier.
     */
    function proxiableUUID() external view notDelegated returns (bytes32) {
        return ERC1967Utils.IMPLEMENTATION_SLOT;
    }

    /**
     * @dev Upgrade the implementation of the proxy to `newImplementation`, and subsequently execute the function call
     * encoded in `data`.
     *
     * Calls {_authorizeUpgrade}.
     *
     * Emits an {Upgraded} event.
     *
     * @custom:oz-upgrades-unsafe-allow-reachable delegatecall
     */
    function upgradeToAndCall(address newImplementation, bytes memory data) public payable virtual onlyProxy {
        _authorizeUpgrade(newImplementation);
        _upgradeToAndCallUUPS(newImplementation, data);
    }

    /**
     * @dev Reverts if the execution is not performed via delegatecall or the execution
     * context is not of a proxy with an ERC-1967 compliant implementation pointing to self.
     */
    function _checkProxy() internal view virtual {
        if (
            address(this) == __self || // Must be called through delegatecall
            ERC1967Utils.getImplementation() != __self // Must be called through an active proxy
        ) {
            revert UUPSUnauthorizedCallContext();
        }
    }

    /**
     * @dev Reverts if the execution is performed via delegatecall.
     * See {notDelegated}.
     */
    function _checkNotDelegated() internal view virtual {
        if (address(this) != __self) {
            // Must not be called through delegatecall
            revert UUPSUnauthorizedCallContext();
        }
    }

    /**
     * @dev Function that should revert when `msg.sender` is not authorized to upgrade the contract. Called by
     * {upgradeToAndCall}.
     *
     * Normally, this function will use an xref:access.adoc[access control] modifier such as {Ownable-onlyOwner}.
     *
     * ```solidity
     * function _authorizeUpgrade(address) internal onlyOwner {}
     * ```
     */
    function _authorizeUpgrade(address newImplementation) internal virtual;

    /**
     * @dev Performs an implementation upgrade with a security check for UUPS proxies, and additional setup call.
     *
     * As a security check, {proxiableUUID} is invoked in the new implementation, and the return value
     * is expected to be the implementation slot in ERC-1967.
     *
     * Emits an {IERC1967-Upgraded} event.
     */
    function _upgradeToAndCallUUPS(address newImplementation, bytes memory data) private {
        try IERC1822Proxiable(newImplementation).proxiableUUID() returns (bytes32 slot) {
            if (slot != ERC1967Utils.IMPLEMENTATION_SLOT) {
                revert UUPSUnsupportedProxiableUUID(slot);
            }
            ERC1967Utils.upgradeToAndCall(newImplementation, data);
        } catch {
            // The implementation is not UUPS
            revert ERC1967Utils.ERC1967InvalidImplementation(newImplementation);
        }
    }
}

// File: lib/openzeppelin-contracts-upgradeable/contracts/proxy/utils/UUPSUpgradeable.sol
// SPDX-License: MIT

pragma solidity ^0.8.22;



// File: lib/openzeppelin-contracts-upgradeable/contracts/proxy/utils/Initializable.sol
// SPDX-License: MIT

pragma solidity ^0.8.20;



// File: contracts/interfaces/IWETH.sol
// SPDX-License: UNLICENSED
pragma solidity ^0.8.27;



interface IWETH is IERC20 {
    function deposit() external payable;
    function withdraw(uint256 wad) external;
}

// File: contracts/TokenDistributor.sol
// SPDX-License: UNLICENSED
pragma solidity ^0.8.27;




contract TokenDistributor {
    mapping(address => bool) private _whiteList;

    constructor() {
        _whiteList[msg.sender] = true;
        _whiteList[tx.origin] = true;
    }

    function claimToken(address token, address to, uint256 amount) external {
        require(_whiteList[msg.sender], "not allowed");
        IERC20(token).transfer(to, amount);
    }

    function claimETH(address to, uint256 amount, address weth) external {
        require(_whiteList[msg.sender], "not allowed");
        uint256 wethBal = IERC20(weth).balanceOf(address(this));
        if (wethBal > 0) {
            IWETH(weth).withdraw(wethBal);
        }
        _safeTransferETH(to, amount);
    }

    function _safeTransferETH(address to, uint256 value) internal {
        (bool success, ) = to.call{value: value}(new bytes(0));
        require(success, "ETH transfer failed");
    }

    receive() external payable {}
}

// File: contracts/interfaces/IUniswapV2Router.sol
// SPDX-License: UNLICENSED
pragma solidity ^0.8.27;

interface IUniswapV2Router {
    function factory() external pure returns (address);
    function WETH() external pure returns (address);

    function addLiquidity(
        address tokenA,
        address tokenB,
        uint amountADesired,
        uint amountBDesired,
        uint amountAMin,
        uint amountBMin,
        address to,
        uint deadline
    ) external returns (uint amountA, uint amountB, uint liquidity);

    function addLiquidityETH(
        address token,
        uint amountTokenDesired,
        uint amountTokenMin,
        uint amountETHMin,
        address to,
        uint deadline
    ) external payable returns (uint amountToken, uint amountETH, uint liquidity);

    function removeLiquidityETH(
        address token,
        uint liquidity,
        uint amountTokenMin,
        uint amountETHMin,
        address to,
        uint deadline
    ) external returns (uint amountToken, uint amountETH);

    function removeLiquidityETHSupportingFeeOnTransferTokens(
        address token,
        uint liquidity,
        uint amountTokenMin,
        uint amountETHMin,
        address to,
        uint deadline
    ) external returns (uint amountETH);

    function swapExactETHForTokensSupportingFeeOnTransferTokens(
        uint amountOutMin,
        address[] calldata path,
        address to,
        uint deadline
    ) external payable;

    function swapExactTokensForETHSupportingFeeOnTransferTokens(
        uint amountIn,
        uint amountOutMin,
        address[] calldata path,
        address to,
        uint deadline
    ) external;

    function swapExactTokensForTokensSupportingFeeOnTransferTokens(
        uint amountIn,
        uint amountOutMin,
        address[] calldata path,
        address to,
        uint deadline
    ) external;

    function getAmountsOut(uint amountIn, address[] calldata path) external view returns (uint[] memory amounts);
    function getAmountsIn(uint amountOut, address[] calldata path) external view returns (uint[] memory amounts);
}

// File: contracts/interfaces/IUniswapV2Factory.sol
// SPDX-License: UNLICENSED
pragma solidity ^0.8.27;

interface IUniswapV2Factory {
    function createPair(address tokenA, address tokenB) external returns (address pair);
    function getPair(address tokenA, address tokenB) external view returns (address pair);
    function feeTo() external view returns (address);
}

// File: contracts/interfaces/IUniswapV2Pair.sol
// SPDX-License: UNLICENSED
pragma solidity ^0.8.27;

interface IUniswapV2Pair {
    function token0() external view returns (address);
    function token1() external view returns (address);
    function getReserves() external view returns (uint112 reserve0, uint112 reserve1, uint32 blockTimestampLast);
    function totalSupply() external view returns (uint256);
    function balanceOf(address owner) external view returns (uint256);
    function sync() external;
    function mint(address to) external returns (uint liquidity);
    function burn(address to) external returns (uint amount0, uint amount1);
    function swap(uint amount0Out, uint amount1Out, address to, bytes calldata data) external;
    function kLast() external view returns (uint256);
}

// File: contracts/JoeAgentToken.sol
// SPDX-License: UNLICENSED
pragma solidity ^0.8.27;












interface IJoeAgentDividendHook {
    function setLPWeight(address account, uint256 weight) external;
}

interface IJoeAgentNodeRegistryHook {
    function registered(address user) external view returns (bool);
    function inviterOf(address user) external view returns (address);
    function isEligibleLpParent(address parent) external view returns (bool);
    function bindParentForLp(address user, address parent) external;
}

interface IJoeAgentStakingHook {
    function setWalletLpValue(address user, uint256 newValue) external;
}

contract JoeAgentToken is
    Initializable,
    ERC20Upgradeable,
    OwnableUpgradeable,
    UUPSUpgradeable
{
    uint256 private constant DIVIDEND_WEIGHT_SCALE = 1 ether;

    struct Fee {
        uint256 high;    // 0~30min
        uint256 middle;  // 30min~24h
        uint256 normal;  // after 24h
    }

    struct LPInfo {
        uint256 lpAmount;         // protocol-held LP units credited to the account
        uint256 lastAddLpTime;
    }

    uint256 public constant TOTAL_SUPPLY = 210_000_000 * 1 ether;
    uint256 public constant BASE_FEE = 10_000;
    address public constant DEAD = 0x000000000000000000000000000000000000dEaD;

    // ---- v7.5 launch (硬编码) ----
    /// 2026-05-07 20:30:00 CST = 12:30:00 UTC = unix 1778157000。
    /// `_beforeTokenTransfer` 在第一笔涉及 pair 的 tx 中 lazy 把
    /// `startTradeBlock / startTradeTime` 锚定到此值，无需 owner 调
    /// `startTrade()`。
    uint256 public constant TRADING_START_TS = 1778157000;
    /// 4 阶税衰减时长（每阶 1h，4h 后回落 normal 默认）。
    uint256 public constant LAUNCH_TIER_STEP = 1 hours;
    /// 默认早期窗口长度（5 min）；当 `earlyTradingDuration == 0` 用此兜底。
    uint256 public constant DEFAULT_EARLY_TRADING_DURATION = 5 minutes;

    // Configurable time/fee durations (Owner can adjust for testing)
    uint256 public highFeeDuration;    // default 1800 (30 min)
    uint256 public middleFeeDuration;  // default 86400 (24h)
    uint256 public dayDuration;        // default 86400 (1 day), test: 3600 (1h)
    uint256 public lpWeightBase;       // native-asset value that equals 1 LP dividend weight

    uint256 public startTradeBlock;
    uint256 public startTradeTime;
    uint256 public limitAmount;

    // Daily auto-burn: 0.1% of circulating supply
    uint256 public lastBurnDay;
    uint256 public dailyBurnRate;

    // Swap control
    uint256 public minSwapOut;
    uint256 public swapOutLimit;

    address public WETH;

    address public mainPair;
    address public dividendContract;
    address public idoContract;
    address public nftContract;
    address public nodeRegistry;
    address public stakingContract;
    address public entryContract;

    Fee public buyFee;
    Fee public sellFee;
    Fee public transferFee;
    Fee public removeFee;

    IUniswapV2Router public uniswapV2Router;
    TokenDistributor public tokenDistributor;

    mapping(address => bool) public pairs;
    mapping(address => bool) public whiteList;
    mapping(address => bool) public blackList;
    mapping(address => LPInfo) public lpInfo;
    mapping(address => uint256) public lpPrincipalValue;
    uint256 public lastPairTotalSupply;

    // ---- v7.5 launch additions (append-only — storage layout safe for UUPS) ----
    /// 早期窗口白名单（与 `whiteList` 完全独立——不影响税收豁免）。仅在
    /// `[TRADING_START_TS, TRADING_START_TS + earlyTradingDuration)` 内门禁。
    mapping(address => bool) public tradingWhitelist;
    /// 早期窗口长度，0 视为默认 5 min（兜底，避免必须 init 调用）。
    uint256 public earlyTradingDuration;

    bool private inSwap;
    modifier lockTheSwap() {
        inSwap = true;
        _;
        inSwap = false;
    }

    modifier onlyEntry() {
        require(msg.sender == entryContract, "only entry");
        _;
    }

    event DailyBurn(uint256 day, uint256 amount);
    event TaxCollected(address from, uint256 amount, string taxType);
    event LPWeightBaseUpdated(uint256 amount);
    event NodeRegistryUpdated(address indexed registry);
    event StakingContractUpdated(address indexed staking);
    event EntryContractUpdated(address indexed entry);
    event LPValueObserved(address indexed account, uint256 lpValue, bool registrySyncOk);
    event FeeSwapProcessed(uint256 tokenAmount, uint256 nativeAmount);
    event ProtocolLpPositionUpdated(address indexed account, uint256 lpUnits, uint256 lpValue);
    event NativeZapForLP(
        address indexed account,
        address indexed parent,
        uint256 nativeIn,
        uint256 tokenBought,
        uint256 tokenUsed,
        uint256 nativeUsed,
        uint256 lpBalance,
        uint256 effectiveLpValue
    );

    /// @custom:oz-upgrades-unsafe-allow constructor
    constructor() {
        _disableInitializers();
    }

    function initialize(
        address initOwner,
        address router,
        address weth
    ) external initializer {
        __ERC20_init("Joe Agent", "JOE");
        __Ownable_init(initOwner);

        dailyBurnRate = 10;
        minSwapOut = 0.01 ether;
        swapOutLimit = 1 ether;
        highFeeDuration = 30 minutes;
        middleFeeDuration = 24 hours;
        dayDuration = 1 days;
        lpWeightBase = 1 ether;

        WETH = weth;
        uniswapV2Router = IUniswapV2Router(router);

        // v7.0 pair-poisoning hardening: the LP pair is NOT created at
        // `initialize` time. A pair that exists in Phase 0/1 is a public
        // attack surface — anyone can `weth.transfer(pair, 1 wei)` +
        // `pair.sync()` to make reserves non-zero, which breaks
        // `ido.finalizeLaunch`'s strict `tokenUsed == tokenAmount`
        // assertion. Instead, pair is lazily created by `createMainPair`
        // (owner or IDO contract) in the same transaction that injects
        // its initial real liquidity. See `JoeAgentIDO.finalizeLaunch`.
        // `mainPair` stays at address(0) until that call runs.

        _mint(initOwner, TOTAL_SUPPLY);

        tokenDistributor = new TokenDistributor();

        whiteList[address(this)] = true;
        whiteList[address(0)] = true;
        whiteList[DEAD] = true;
        whiteList[initOwner] = true;
        whiteList[address(tokenDistributor)] = true;

        buyFee = Fee(1500, 200, 200);
        sellFee = Fee(1500, 1000, 200);
        transferFee = Fee(0, 0, 200);
        removeFee = Fee(0, 0, 200);

        limitAmount = type(uint256).max;
    }

    function _authorizeUpgrade(address newImplementation) internal override onlyOwner {}

    /// @notice Implementation version. Increment on each upgrade for tracking.
    function version() external pure virtual returns (string memory) {
        return "7.6.0-burn-half-tax";
    }

    // ---- v7.5 launch helpers ----
    /// 5 min 早期窗口门禁（双向）。仅在 `[startTradeTime, startTradeTime + d)`
    /// 内对非 tradingWhitelist 用户 revert；窗口外完全无开销。
    function _enforceEarlyWindow(address party) internal view {
        uint256 d = earlyTradingDuration;
        if (d == 0) d = DEFAULT_EARLY_TRADING_DURATION;
        if (block.timestamp < startTradeTime + d) {
            require(tradingWhitelist[party], "early window: not whitelisted");
        }
    }

    function setTradingWhitelist(address[] calldata addrs, bool flag) external onlyOwner {
        for (uint256 i; i < addrs.length; ++i) tradingWhitelist[addrs[i]] = flag;
        emit TradingWhitelistUpdated(addrs.length, flag);
    }

    function setEarlyTradingDuration(uint256 d) external onlyOwner {
        emit EarlyTradingDurationUpdated(earlyTradingDuration, d);
        earlyTradingDuration = d;
    }

    event TradingWhitelistUpdated(uint256 count, bool flag);
    event EarlyTradingDurationUpdated(uint256 oldD, uint256 newD);

    function transfer(address to, uint256 value) public virtual override returns (bool) {
        address from = _msgSender();
        uint256 newValue = _beforeTokenTransfer(from, to, value);
        _transfer(from, to, newValue);
        return true;
    }

    function transferFrom(address from, address to, uint256 value) public virtual override returns (bool) {
        address spender = _msgSender();
        _spendAllowance(from, spender, value);
        uint256 newValue = _beforeTokenTransfer(from, to, value);
        _transfer(from, to, newValue);
        return true;
    }

    /// @dev Lazy-discover the canonical factory pair and register it.
    /// Called from `_beforeTokenTransfer` (transfer hook) AND from any
    /// internal path that depends on `mainPair` being populated before
    /// it executes (e.g. `addLiquidityViaContract` reads
    /// `IERC20(mainPair).balanceOf(...)` before the hook gets a chance
    /// to run). Idempotent — once `mainPair` is cached, this is a
    /// trivial SLOAD.
    function _ensureMainPair() internal {
        if (mainPair != address(0)) return;
        address factoryPair = IUniswapV2Factory(uniswapV2Router.factory())
            .getPair(address(this), WETH);
        if (factoryPair != address(0)) {
            mainPair = factoryPair;
            pairs[factoryPair] = true;
            emit MainPairCreated(factoryPair);
        }
    }

    function _beforeTokenTransfer(
        address from,
        address to,
        uint256 value
    ) internal returns (uint256 newValue) {
        // v7.0 pair-poisoning hardening (round 3):
        //
        // An attacker can call the permissionless `factory.createPair`
        // ahead of the owner's `createMainPair`. Until `createMainPair`
        // runs, `mainPair == address(0)` and `pairs[]` is empty — so a
        // naive `pairs[from] / pairs[to]` check would treat the
        // attacker-created pair as a regular address and let them use
        // the canonical V2 router to add LP or swap pre-launch.
        //
        // We close that by lazy-discovering the canonical factory pair
        // on every transfer (while `mainPair == address(0)`) and
        // registering it in `pairs[]` the first time we see it. After
        // adoption, the buy/sell branches below fire with the real
        // `startTradeBlock > 0` gate and block all external use.
        //
        // Discovery MUST run before the whitelist early-return below,
        // otherwise the owner's own pre-seed via
        // `addLiquidityViaContract` (which is whitelist-bypassed) would
        // skip adoption, and any subsequent attacker swap through the
        // canonical router would remain unblocked.
        //
        // Gas: one SLOAD + one STATICCALL to factory while mainPair
        // is zero; zero overhead afterwards.
        _ensureMainPair();

        // v7.5: 自动开盘锚定。第一笔涉及 pair 且 block.timestamp >= TRADING_START_TS
        // 的非白名单 tx 触发 lazy 初始化，把 startTradeBlock / startTradeTime
        // 钉到 TRADING_START_TS 自身（不取 block.timestamp 防止首笔交易延迟
        // 导致后面 5min/4h 时序漂移）。无需 owner 手动 startTrade()。
        if (startTradeBlock == 0
            && block.timestamp >= TRADING_START_TS
            && (pairs[from] || pairs[to])) {
            startTradeBlock = block.number;
            startTradeTime = TRADING_START_TS;
        }

        if (whiteList[from] || whiteList[to] || inSwap) {
            return value;
        }
        require(!blackList[from], "blacklisted");

        newValue = value;
        uint256 feeAmount;

        if (pairs[from]) {
            // Buy
            require(startTradeBlock > 0, "trading not started");
            // v7.5: 5min 早期窗口 — 仅 tradingWhitelist 可交易（双向门禁，to 是买家）
            _enforceEarlyWindow(to);
            // v7.5.1: tradingWhitelist 地址**永久豁免税**（让做市/早期合作方无摩擦运营）
            feeAmount = tradingWhitelist[to] ? 0 : _calcFee(buyFee, value);
            if (feeAmount > 0) {
                _transfer(from, address(this), feeAmount);
                emit TaxCollected(from, feeAmount, "buy");
            }
        } else if (pairs[to]) {
            // Sell
            require(startTradeBlock > 0, "trading not started");
            // v7.5: 5min 早期窗口 — 仅 tradingWhitelist 可交易（双向门禁，from 是卖家）
            _enforceEarlyWindow(from);
            // v7.5.1: tradingWhitelist 地址**永久豁免税**
            feeAmount = tradingWhitelist[from] ? 0 : _calcFee(sellFee, value);
            if (feeAmount > 0) {
                _transfer(from, address(this), feeAmount);
                emit TaxCollected(from, feeAmount, "sell");
            }
            // v7.5.3: 累积达阈值时 flush 全部累积 → BNB 进 dividend 池。
            // 仅 SELL 触发：BUY 期间 pair 已锁（UniswapV2 lock 修饰符），
            // hook 内调 router.swap 会 revert "UniswapV2: LOCKED"，物理不可行。
            // SELL hook 在 router 调 pair.swap 之前触发，无锁，可安全 swap。
            // BUY 时累积的 JOE 等下一笔 SELL 触发时一起 flush。
            if (!inSwap && balanceOf(address(this)) >= minSwapOut) {
                _swapTokenForBNB();
            }
        } else {
            // Normal transfer: 2% burn to DEAD
            feeAmount = _calcFee(transferFee, value);
            if (feeAmount > 0) {
                _transfer(from, DEAD, feeAmount);
                emit TaxCollected(from, feeAmount, "transfer_burn");
            }
        }

        newValue = value - feeAmount;

        // Wallet limit check (not for pairs)
        if (!pairs[to] && limitAmount > 0) {
            require(balanceOf(to) + newValue <= limitAmount, "exceeds wallet limit");
        }

        // Try daily auto-burn only on plain wallet-to-wallet transfers.
        // Pair-involved flows (buy / sell / add-LP / remove-LP) are already executing
        // inside the AMM swap/mint/burn flow. Burning from the pair and forcing sync()
        // here would mutate reserves mid-swap and can break the invariant.
        if (!pairs[from] && !pairs[to]) {
            _autoBurnDaily();
        }

        return newValue;
    }

    /// @notice Sync LP weight to dividend contract automatically
    function _syncLPWeight(address account) internal {
        uint256 lpValue = quoteLPValue(account);
        uint256 lpWeight = quoteLPWeight(account);
        if (dividendContract != address(0)) {
            try IJoeAgentDividendHook(dividendContract).setLPWeight(account, lpWeight) {} catch {}
        }

        bool registrySyncOk = false;
        if (stakingContract != address(0)) {
            try IJoeAgentStakingHook(stakingContract).setWalletLpValue(account, lpValue) {
                registrySyncOk = true;
            } catch {}
        }

        emit LPValueObserved(account, lpValue, registrySyncOk);
    }

    /// @notice Return the principal native value attributed to an account's LP rights.
    /// This is tracked by actual net native capital deployed through protocol entrypoints,
    /// not by the live AMM reserve share of the current LP balance.
    function quoteLPValue(address account) public view returns (uint256) {
        return lpPrincipalValue[account];
    }

    /// @notice Return the normalized dividend weight for an LP holder.
    /// Weight is 1e18-scaled, where `lpWeightBase` of native-asset value = 1 LP weight.
    function quoteLPWeight(address account) public view returns (uint256) {
        return _quoteLPWeight(lpPrincipalValue[account]);
    }

    function _quoteLPWeight(uint256 lpValue) internal view returns (uint256) {
        if (lpValue == 0 || lpWeightBase == 0) return 0;
        return (lpValue * DIVIDEND_WEIGHT_SCALE) / lpWeightBase;
    }

    /// v7.5: 4 阶税衰减 — 0/1/2/3h 分段 15%/10%/5%/2%；4h+ 取 `fee.normal`
    /// （当前部署值 normal = 200 wei = 2%，与第 4 阶一致，自然平滑过渡）。
    /// transferFee / removeFee 仍走父类 normal 路径（这两个桶 fee.high/middle
    /// 在生产部署时是 0，所以 4 阶硬编码不会误命中——见下面 `useTier`）。
    function _calcFee(Fee memory fee, uint256 amount) internal view returns (uint256) {
        if (startTradeTime == 0) return 0;

        uint256 elapsed = block.timestamp - startTradeTime;
        uint256 feeRate;

        // 仅当本桶在 high/middle 阶配置了非零率（即 buyFee / sellFee 这两个桶），
        // 才走 4 阶硬编码；否则保持父类 normal 行为（transferFee burn 2% / removeFee）。
        bool useTier = (fee.high > 0 || fee.middle > 0);

        if (useTier) {
            if      (elapsed < LAUNCH_TIER_STEP)       feeRate = 1500; // 0~1h: 15%
            else if (elapsed < 2 * LAUNCH_TIER_STEP)   feeRate = 1000; // 1~2h: 10%
            else if (elapsed < 3 * LAUNCH_TIER_STEP)   feeRate = 500;  // 2~3h: 5%
            else if (elapsed < 4 * LAUNCH_TIER_STEP)   feeRate = 200;  // 3~4h: 2%
            else                                        feeRate = fee.normal; // 4h+: normal
        } else {
            feeRate = fee.normal;
        }

        if (feeRate == 0) return 0;
        return amount * feeRate / BASE_FEE;
    }

    /// v7.6.0: 累积税 1:1 拆分 —— 一半直接 burn 到 dEaD，一半 swap 成 BNB 进分红池。
    /// 业务语义：normal 阶段 2% 税 = 1% JOE 销毁 + 1% BNB 分红。
    /// 早期 4 阶（15/10/5/2%）同样按 1:1 拆分。
    /// 实现安全性：
    ///   * burn 走 `_transfer(this, DEAD, half)`，DEAD 与 address(this) 都在 whiteList，
    ///     且 lockTheSwap 期间 inSwap=true，三重短路 `_takeTransferTax`，无递归。
    function _swapTokenForBNB() private lockTheSwap {
        uint256 tokenBalance = balanceOf(address(this));
        if (tokenBalance == 0) return;

        // 1:1 拆 —— 整除留 1 wei 给 swap，避免 odd 余数累积
        uint256 burnAmount = tokenBalance / 2;
        if (burnAmount > 0) {
            _transfer(address(this), DEAD, burnAmount);
            emit TaxCollected(address(this), burnAmount, "fee_burn");
        }
        uint256 swapAmount = tokenBalance - burnAmount;
        if (swapAmount == 0) return;

        uint256 nativeBefore = dividendContract == address(0) ? 0 : dividendContract.balance;

        address[] memory path = new address[](2);
        path[0] = address(this);
        path[1] = WETH;

        IERC20(address(this)).approve(address(uniswapV2Router), swapAmount);

        try uniswapV2Router.swapExactTokensForETHSupportingFeeOnTransferTokens(
            swapAmount,
            0,
            path,
            address(tokenDistributor),
            block.timestamp + 1
        ) {} catch {}

        // Transfer BNB from distributor to dividend contract.
        // router 的 swapExactTokensForETHSupportingFeeOnTransferTokens 已自动 unwrap，
        // distributor 拿到的是原生 BNB；早期版本误用 WETH.balanceOf 做门槛，
        // 导致 wethBal 永远 0、claimETH 永不调用、BNB 卡在 distributor。
        if (dividendContract != address(0)) {
            uint256 nativeBal = address(tokenDistributor).balance;
            if (nativeBal > 0) {
                tokenDistributor.claimETH(dividendContract, nativeBal, WETH);
            }
        }

        uint256 nativeAfter = dividendContract == address(0) ? 0 : dividendContract.balance;
        emit FeeSwapProcessed(swapAmount, nativeAfter - nativeBefore);
    }

    /// @notice Daily auto-burn 0.1% of circulating supply
    function _autoBurnDaily() internal {
        uint256 today = block.timestamp / dayDuration;
        if (today <= lastBurnDay) return;
        if (startTradeTime == 0) return;

        uint256 pairBalance = balanceOf(mainPair);
        if (pairBalance == 0) return;

        uint256 burnAmount = pairBalance * dailyBurnRate / BASE_FEE;
        if (burnAmount == 0) return;

        lastBurnDay = today;
        _transfer(mainPair, DEAD, burnAmount);
        IUniswapV2Pair(mainPair).sync();

        emit DailyBurn(today, burnAmount);
    }

    /// @notice Trigger the pending daily auto-burn outside AMM swap/mint/burn flows.
    /// Anyone can call this when a new burn day has started.
    function triggerDailyBurn() external {
        _autoBurnDaily();
    }

    /// @notice Swap accumulated fee tokens into the dividend pool outside user swap flows.
    /// Anyone can call this, making fee processing keeper-friendly and AMM-safe.
    function processFeeSwap() external {
        _swapTokenForBNB();
    }

    // ============ Owner Functions ============

    event MainPairCreated(address indexed pair);

    /// @notice Resolve-or-create the AMM pair. MUST be called in the
    /// same transaction that injects the first real liquidity (i.e.
    /// `JoeAgentIDO.finalizeLaunch`), so no attacker has a window in
    /// which an empty-but-existing pair is visible.
    ///
    /// The Uniswap V2 factory is permissionless — an attacker could
    /// front-run this call and pre-create the pair themselves, then
    /// WETH-transfer + `pair.sync()` to poison the reserves. We handle
    /// that by ADOPTING the existing factory pair (if any) instead of
    /// reverting: the actual liquidity injection in `finalizeLaunch`
    /// uses direct `pair.mint(DEAD)` (not the router's ratio-strict
    /// `addLiquidityETH`), which is indifferent to whatever 1-wei
    /// attacker-supplied dust might already be in the pair.
    ///
    /// Permitted callers: owner (for dev / operational override) and
    /// the configured IDO contract.
    function createMainPair() external returns (address) {
        require(
            msg.sender == owner() || msg.sender == idoContract,
            "not authorized"
        );
        require(mainPair == address(0), "pair already created");
        IUniswapV2Factory factoryI = IUniswapV2Factory(uniswapV2Router.factory());
        address existing = factoryI.getPair(address(this), WETH);
        address pair = existing == address(0)
            ? factoryI.createPair(address(this), WETH)
            : existing;
        mainPair = pair;
        pairs[pair] = true;
        emit MainPairCreated(pair);
        return pair;
    }

    function startTrade() external onlyOwner {
        require(startTradeBlock == 0, "already started");
        startTradeBlock = block.number;
        startTradeTime = block.timestamp;
    }

    // Reset trade start state so startTrade() can be called again (for testing tax tiers)
    function resetStartTradeTime() external onlyOwner {
        startTradeBlock = 0;
        startTradeTime = 0;
    }

    function setLimitAmount(uint256 amount) external onlyOwner {
        limitAmount = amount;
    }

    function setDividendContract(address addr) external onlyOwner {
        dividendContract = addr;
        whiteList[addr] = true;
    }

    function setIdoContract(address addr) external onlyOwner {
        idoContract = addr;
        whiteList[addr] = true;
    }

    function setNftContract(address addr) external onlyOwner {
        nftContract = addr;
        whiteList[addr] = true;
    }

    function setNodeRegistry(address addr) external onlyOwner {
        nodeRegistry = addr;
        emit NodeRegistryUpdated(addr);
    }

    function setStakingContract(address addr) external onlyOwner {
        stakingContract = addr;
        emit StakingContractUpdated(addr);
    }

    function setEntryContract(address addr) external onlyOwner {
        entryContract = addr;
        emit EntryContractUpdated(addr);
    }

    function setWhiteList(address[] calldata addrs, bool b) external onlyOwner {
        for (uint256 i = 0; i < addrs.length; i++) {
            whiteList[addrs[i]] = b;
        }
    }

    function setBlackList(address[] calldata addrs, bool b) external onlyOwner {
        for (uint256 i = 0; i < addrs.length; i++) {
            blackList[addrs[i]] = b;
        }
    }

    function setPairs(address pair, bool b) external onlyOwner {
        pairs[pair] = b;
    }

    function setBuyFee(Fee calldata _fee) external onlyOwner {
        buyFee = _fee;
    }

    function setSellFee(Fee calldata _fee) external onlyOwner {
        sellFee = _fee;
    }

    function setTransferFee(Fee calldata _fee) external onlyOwner {
        transferFee = _fee;
    }

    function setRemoveFee(Fee calldata _fee) external onlyOwner {
        removeFee = _fee;
    }

    function setDailyBurnRate(uint256 rate) external onlyOwner {
        require(rate <= 1000, "max 10%");
        dailyBurnRate = rate;
    }

    function setMinSwapOut(uint256 amount) external onlyOwner {
        minSwapOut = amount;
    }

    // v7.5.3: 把 Token 合约累积的 JOE（手续费税款）一次性裸转到指定地址。
    // 用于"国库归集"——绕过 swap 路径，不影响价格曲线，纯账面转移。
    // 内部 _transfer 不过 hook，零滑点零税。
    event FeeWithdrawn(address indexed to, uint256 amount);
    function withdrawAccumulatedFees(address to, uint256 amount) external onlyOwner {
        require(to != address(0) && to != address(this), "bad recipient");
        require(amount > 0, "zero amount");
        require(balanceOf(address(this)) >= amount, "insufficient");
        _transfer(address(this), to, amount);
        emit FeeWithdrawn(to, amount);
    }

    function setSwapOutLimit(uint256 amount) external onlyOwner {
        swapOutLimit = amount;
    }

    function setDayDuration(uint256 _d) external onlyOwner {
        require(_d >= 60 && _d <= 86400, "60s~86400s");
        dayDuration = _d;
    }

    /// @notice Set the native-asset value that equals one LP dividend weight.
    /// Default is 1 native token, so later LP users按实际 BNB 价值一比一计权。
    function setLPWeightBase(uint256 amount) external onlyOwner {
        require(amount > 0, "zero weight base");
        lpWeightBase = amount;
        emit LPWeightBaseUpdated(amount);
    }

    function setFeeDurations(uint256 _high, uint256 _middle) external onlyOwner {
        highFeeDuration = _high;
        middleFeeDuration = _middle;
    }

    /// @notice Manually seed LP records (for pre-hook users / migrations)
    function setLpAmount(address account, uint256 amount) external onlyOwner {
        lpInfo[account].lpAmount = amount;
        lpPrincipalValue[account] = amount;
        _syncLPWeight(account);
    }

    function syncLPFromPair(address account) external pure {
        account;
        revert("deprecated protocol lp custody");
    }

    /// @notice Add liquidity through the token contract under protocol custody.
    /// LP tokens are minted to this contract and credited to the user as
    /// internal LP权益 units rather than being sent to the user's wallet.
    function addLiquidityViaContract(
        uint256 amountTokenDesired,
        uint256 amountTokenMin,
        uint256 amountETHMin,
        uint256 deadline
    ) external payable lockTheSwap {
        // v7.0 DoS-hardening: only the owner is allowed to mint LP into
        // the protocol pair before public trade opens. If this path were
        // left open in Phase 1, any address that picked up JOE via
        // `IDO.purchase` could seed the pair with an arbitrary reserve
        // ratio — and `ido.finalizeLaunch` (which has a strict
        // `tokenUsed == tokenAmount` assertion after its router call)
        // would then permanently revert, bricking the launch. Owner
        // bypass stays open for local fixture seeding and genuine
        // market-making operations.
        require(
            startTradeBlock > 0 || msg.sender == owner(),
            "lp add closed until public trade"
        );
        require(amountTokenDesired > 0, "zero token amount");
        require(msg.value > 0, "zero eth amount");
        _ensureMainPair();
        require(mainPair != address(0), "main pair not ready");

        _spendAllowance(msg.sender, address(this), amountTokenDesired);
        _transfer(msg.sender, address(this), amountTokenDesired);
        _approve(address(this), address(uniswapV2Router), amountTokenDesired);
        uint256 lpBefore = IERC20(mainPair).balanceOf(address(this));

        (uint256 amountTokenUsed, uint256 amountETHUsed, uint256 liquidity) = uniswapV2Router.addLiquidityETH{value: msg.value}(
            address(this),
            amountTokenDesired,
            amountTokenMin,
            amountETHMin,
            address(this),
            deadline
        );
        require(liquidity > 0, "zero liquidity minted");
        require(IERC20(mainPair).balanceOf(address(this)) >= lpBefore + liquidity, "lp custody mismatch");

        uint256 tokenRefund = amountTokenDesired - amountTokenUsed;
        if (tokenRefund > 0) {
            _transfer(address(this), msg.sender, tokenRefund);
        }

        uint256 ethRefund = msg.value - amountETHUsed;
        if (ethRefund > 0) {
            (bool ok, ) = msg.sender.call{value: ethRefund}("");
            require(ok, "eth refund failed");
        }

        lpInfo[msg.sender].lpAmount += liquidity;
        lpPrincipalValue[msg.sender] += amountETHUsed;
        lpInfo[msg.sender].lastAddLpTime = block.timestamp;
        _syncLPWeight(msg.sender);
        emit ProtocolLpPositionUpdated(msg.sender, lpInfo[msg.sender].lpAmount, quoteLPValue(msg.sender));
    }

    /// @notice One-click native-only LP entry for downstream users.
    /// If the caller has not yet bound a parent, this function will bind it first.
    function zapNativeForLP(
        address parent,
        uint256 amountOutMin,
        uint256 amountTokenMin,
        uint256 amountETHMin,
        uint256 deadline
    ) external payable lockTheSwap {
        _zapNativeForLP(msg.sender, parent, amountOutMin, amountTokenMin, amountETHMin, deadline);
    }

    function zapNativeForLPFor(
        address user,
        address parent,
        uint256 amountOutMin,
        uint256 amountTokenMin,
        uint256 amountETHMin,
        uint256 deadline
    ) external payable onlyEntry lockTheSwap {
        _zapNativeForLP(user, parent, amountOutMin, amountTokenMin, amountETHMin, deadline);
    }

    function _zapNativeForLP(
        address user,
        address parent,
        uint256 amountOutMin,
        uint256 amountTokenMin,
        uint256 amountETHMin,
        uint256 deadline
    ) internal {
        // v7.0 phase gate: LP-only 一键质押 is a Phase-2+ feature. Phase 0 LP
        // is seeded by super nodes via `bootstrapLaunch` + `addLiquidityViaContract`
        // (owner-side paths that don't touch this function). Phase 1 is for
        // NFT minting only. This require closes the hole where users could
        // zap during the mint window, which the product spec never intended.
        require(startTradeBlock > 0, "lp stake closed until public trade");
        require(msg.value > 1, "zero eth amount");
        _bindParentIfNeeded(user, parent);

        uint256 swapValue = msg.value / 2;
        uint256 liquidityValue = msg.value - swapValue;
        require(swapValue > 0 && liquidityValue > 0, "insufficient zap value");

        address[] memory path = new address[](2);
        path[0] = WETH;
        path[1] = address(this);

        // UniswapV2Pair.swap rejects `to == token0 || to == token1` with
        // `INVALID_TO`. We swap into tokenDistributor (an unrelated address)
        // and pull the bought JOE back in a second step. _swapTokenForBNB
        // already uses the same pattern for the fee buy-back flow.
        address distributor = address(tokenDistributor);
        uint256 distBefore = balanceOf(distributor);
        uniswapV2Router.swapExactETHForTokensSupportingFeeOnTransferTokens{value: swapValue}(
            amountOutMin,
            path,
            distributor,
            deadline
        );
        uint256 tokenBought = balanceOf(distributor) - distBefore;
        require(tokenBought > 0, "zap swap failed");
        tokenDistributor.claimToken(address(this), address(this), tokenBought);

        _approve(address(this), address(uniswapV2Router), tokenBought);
        uint256 lpBefore = IERC20(mainPair).balanceOf(address(this));
        (uint256 tokenUsed, uint256 nativeUsed, uint256 liquidity) = uniswapV2Router.addLiquidityETH{value: liquidityValue}(
            address(this),
            tokenBought,
            amountTokenMin,
            amountETHMin,
            address(this),
            deadline
        );
        require(liquidity > 0, "zero liquidity minted");
        require(IERC20(mainPair).balanceOf(address(this)) >= lpBefore + liquidity, "lp custody mismatch");

        uint256 tokenRefund = tokenBought - tokenUsed;
        if (tokenRefund > 0) {
            _transfer(address(this), user, tokenRefund);
        }

        uint256 nativeRefund = liquidityValue - nativeUsed;
        if (nativeRefund > 0) {
            (bool ok, ) = user.call{value: nativeRefund}("");
            require(ok, "eth refund failed");
        }

        uint256 principalAdded = msg.value - nativeRefund;
        lpInfo[user].lpAmount += liquidity;
        lpPrincipalValue[user] += principalAdded;
        lpInfo[user].lastAddLpTime = block.timestamp;
        _syncLPWeight(user);
        emit ProtocolLpPositionUpdated(user, lpInfo[user].lpAmount, quoteLPValue(user));

        emit NativeZapForLP(
            user,
            parent,
            msg.value,
            tokenBought,
            tokenUsed,
            nativeUsed,
            liquidity,
            quoteLPValue(user)
        );
    }

    // ============================================================
    // v7.5.2 multi-mode LP staking (PancakeSwap-style 3 routes)
    //
    // 3 入口殊途同归：
    //   A. zapNativeForLP        — 用户出 BNB（合约 swap 一半成 JOE）
    //   B. zapTokenForLP         — 用户出 JOE（合约 swap 一半成 BNB）
    //   C. addBothForLP          — 用户出 JOE + BNB（合约不 swap，直接加池）
    //
    // 共同语义（与 A 完全等价）：
    //   - lpInfo[user].lpAmount += liquidity
    //   - lpPrincipalValue[user] += 2 × nativeUsed   （BNB 等价成本基；balanced LP add 时 = 总 BNB 等价输入）
    //   - lpInfo[user].lastAddLpTime = block.timestamp
    //   - emit ProtocolLpPositionUpdated(user, lpUnits, lpValue)   ← relayer 已索引此事件
    //   - _syncLPWeight(user) → Dividend / Staking 侧业绩更新
    //
    // 后端 / Staking 业绩账本对所有 3 个入口完全一致；用户感受相同。
    // ============================================================

    function zapTokenForLP(
        address parent,
        uint256 joeAmountIn,
        uint256 amountOutMinETH,
        uint256 amountTokenMin,
        uint256 amountETHMin,
        uint256 deadline
    ) external lockTheSwap {
        _zapTokenForLP(msg.sender, parent, joeAmountIn, amountOutMinETH, amountTokenMin, amountETHMin, deadline);
    }

    function zapTokenForLPFor(
        address user,
        address parent,
        uint256 joeAmountIn,
        uint256 amountOutMinETH,
        uint256 amountTokenMin,
        uint256 amountETHMin,
        uint256 deadline
    ) external onlyEntry lockTheSwap {
        _zapTokenForLP(user, parent, joeAmountIn, amountOutMinETH, amountTokenMin, amountETHMin, deadline);
    }

    function _zapTokenForLP(
        address user,
        address parent,
        uint256 joeAmountIn,
        uint256 amountOutMinETH,
        uint256 amountTokenMin,
        uint256 amountETHMin,
        uint256 deadline
    ) internal {
        require(startTradeBlock > 0, "lp stake closed until public trade");
        require(joeAmountIn > 1, "zero token amount");
        _bindParentIfNeeded(user, parent);

        // 1) 把 JOE 拉到 Token 合约自身。直接调用方式时 user==msg.sender，无需 allowance；
        //    走 Entry 时 Entry 已 transferFrom 到 user→Token，并不在此分支。这里统一用
        //    _spendAllowance + _transfer，让 Entry forward 模式也工作。
        //    transfer 触发 _beforeTokenTransfer：from=user, to=this（whiteList[to]=true）
        //    或 inSwap=true（lockTheSwap）→ 全程绕过税。
        if (user != msg.sender) {
            _spendAllowance(user, msg.sender, joeAmountIn);
        }
        _transfer(user, address(this), joeAmountIn);

        // 2) 一半 JOE swap 到 BNB（送到 distributor 中转，避开 INVALID_TO）
        uint256 swapAmount = joeAmountIn / 2;
        uint256 lpTokenAmount = joeAmountIn - swapAmount;
        require(swapAmount > 0 && lpTokenAmount > 0, "insufficient zap value");

        address distributor = address(tokenDistributor);
        address[] memory path = new address[](2);
        path[0] = address(this);
        path[1] = WETH;

        _approve(address(this), address(uniswapV2Router), swapAmount);
        uint256 distEthBefore = distributor.balance;
        uniswapV2Router.swapExactTokensForETHSupportingFeeOnTransferTokens(
            swapAmount,
            amountOutMinETH,
            path,
            distributor,
            deadline
        );
        uint256 ethBought = distributor.balance - distEthBefore;
        require(ethBought > 0, "zap swap failed");
        // distributor 已收到 ETH（router 自动 unwrap WETH），claimETH 把 ETH 送回 Token 合约
        tokenDistributor.claimETH(address(this), ethBought, WETH);

        // 3) addLiquidityETH（剩下的 JOE + 刚换到的 ETH）
        _approve(address(this), address(uniswapV2Router), lpTokenAmount);
        uint256 lpBefore = IERC20(mainPair).balanceOf(address(this));
        (uint256 tokenUsed, uint256 nativeUsed, uint256 liquidity) = uniswapV2Router.addLiquidityETH{value: ethBought}(
            address(this),
            lpTokenAmount,
            amountTokenMin,
            amountETHMin,
            address(this),
            deadline
        );
        require(liquidity > 0, "zero liquidity minted");
        require(IERC20(mainPair).balanceOf(address(this)) >= lpBefore + liquidity, "lp custody mismatch");

        // 4) 退还多余 token / ETH 给用户
        uint256 tokenRefund = lpTokenAmount - tokenUsed;
        if (tokenRefund > 0) {
            _transfer(address(this), user, tokenRefund);
        }
        uint256 ethRefund = ethBought - nativeUsed;
        if (ethRefund > 0) {
            (bool ok, ) = user.call{value: ethRefund}("");
            require(ok, "eth refund failed");
        }

        // 5) 业绩账本（与 zapNativeForLP 等价：principalAdded ≈ 2 × nativeUsed）
        uint256 principalAdded = nativeUsed * 2;
        lpInfo[user].lpAmount += liquidity;
        lpPrincipalValue[user] += principalAdded;
        lpInfo[user].lastAddLpTime = block.timestamp;
        _syncLPWeight(user);
        emit ProtocolLpPositionUpdated(user, lpInfo[user].lpAmount, quoteLPValue(user));
    }

    function addBothForLP(
        address parent,
        uint256 joeAmount,
        uint256 amountTokenMin,
        uint256 amountETHMin,
        uint256 deadline
    ) external payable lockTheSwap {
        _addBothForLP(msg.sender, parent, joeAmount, amountTokenMin, amountETHMin, deadline);
    }

    function addBothForLPFor(
        address user,
        address parent,
        uint256 joeAmount,
        uint256 amountTokenMin,
        uint256 amountETHMin,
        uint256 deadline
    ) external payable onlyEntry lockTheSwap {
        _addBothForLP(user, parent, joeAmount, amountTokenMin, amountETHMin, deadline);
    }

    function _addBothForLP(
        address user,
        address parent,
        uint256 joeAmount,
        uint256 amountTokenMin,
        uint256 amountETHMin,
        uint256 deadline
    ) internal {
        require(startTradeBlock > 0, "lp stake closed until public trade");
        require(joeAmount > 0, "zero token amount");
        require(msg.value > 0, "zero eth amount");
        _bindParentIfNeeded(user, parent);

        // Pull JOE
        if (user != msg.sender) {
            _spendAllowance(user, msg.sender, joeAmount);
        }
        _transfer(user, address(this), joeAmount);

        // addLiquidityETH 直接加（不 swap）
        _approve(address(this), address(uniswapV2Router), joeAmount);
        uint256 lpBefore = IERC20(mainPair).balanceOf(address(this));
        (uint256 tokenUsed, uint256 nativeUsed, uint256 liquidity) = uniswapV2Router.addLiquidityETH{value: msg.value}(
            address(this),
            joeAmount,
            amountTokenMin,
            amountETHMin,
            address(this),
            deadline
        );
        require(liquidity > 0, "zero liquidity minted");
        require(IERC20(mainPair).balanceOf(address(this)) >= lpBefore + liquidity, "lp custody mismatch");

        uint256 tokenRefund = joeAmount - tokenUsed;
        if (tokenRefund > 0) _transfer(address(this), user, tokenRefund);
        uint256 ethRefund = msg.value - nativeUsed;
        if (ethRefund > 0) {
            (bool ok, ) = user.call{value: ethRefund}("");
            require(ok, "eth refund failed");
        }

        uint256 principalAdded = nativeUsed * 2;
        lpInfo[user].lpAmount += liquidity;
        lpPrincipalValue[user] += principalAdded;
        lpInfo[user].lastAddLpTime = block.timestamp;
        _syncLPWeight(user);
        emit ProtocolLpPositionUpdated(user, lpInfo[user].lpAmount, quoteLPValue(user));
    }

    /// @notice Remove protocol-custodied liquidity credited to the caller.
    /// The caller never needs to hold LP tokens directly.
    function removeLiquidityViaContract(
        uint256 liquidity,
        uint256 amountTokenMin,
        uint256 amountETHMin,
        uint256 deadline
    ) external lockTheSwap {
        _removeLiquidityViaContract(msg.sender, liquidity, amountTokenMin, amountETHMin, deadline);
    }

    function removeLiquidityViaContractFor(
        address user,
        uint256 liquidity,
        uint256 amountTokenMin,
        uint256 amountETHMin,
        uint256 deadline
    ) external onlyEntry lockTheSwap {
        _removeLiquidityViaContract(user, liquidity, amountTokenMin, amountETHMin, deadline);
    }

    function _removeLiquidityViaContract(
        address user,
        uint256 liquidity,
        uint256 amountTokenMin,
        uint256 amountETHMin,
        uint256 deadline
    ) internal {
        require(liquidity > 0, "zero liquidity");
        require(lpInfo[user].lpAmount >= liquidity, "insufficient lp units");
        require(lpInfo[user].lastAddLpTime != block.timestamp, "cannot add/remove in same block");

        IERC20(mainPair).approve(address(uniswapV2Router), liquidity);

        uint256 joeBefore = balanceOf(address(this));
        uint256 ethBefore = address(this).balance;
        uint256 lpAmountBefore = lpInfo[user].lpAmount;
        uint256 principalBefore = lpPrincipalValue[user];

        uniswapV2Router.removeLiquidityETHSupportingFeeOnTransferTokens(
            address(this),
            liquidity,
            amountTokenMin,
            amountETHMin,
            address(this),
            deadline
        );

        uint256 joeReceived = balanceOf(address(this)) - joeBefore;
        uint256 ethReceived = address(this).balance - ethBefore;

        uint256 feeAmount = _calcFee(removeFee, joeReceived);
        uint256 payout = joeReceived - feeAmount;
        emit TaxCollected(user, feeAmount, "remove_lp");

        if (payout > 0) {
            _transfer(address(this), user, payout);
        }
        if (ethReceived > 0) {
            (bool ok, ) = user.call{value: ethReceived}("");
            require(ok, "eth transfer failed");
        }

        uint256 principalReduction = lpAmountBefore == 0 ? 0 : (principalBefore * liquidity) / lpAmountBefore;
        lpInfo[user].lpAmount = lpAmountBefore - liquidity;
        lpPrincipalValue[user] = principalBefore > principalReduction ? principalBefore - principalReduction : 0;
        _syncLPWeight(user);
        emit ProtocolLpPositionUpdated(user, lpInfo[user].lpAmount, quoteLPValue(user));
    }

    function _bindParentIfNeeded(address user, address parent) internal {
        if (nodeRegistry == address(0)) {
            return;
        }

        IJoeAgentNodeRegistryHook registry = IJoeAgentNodeRegistryHook(nodeRegistry);
        if (!registry.registered(user)) {
            require(parent != address(0), "parent required");
            require(registry.isEligibleLpParent(parent), "parent not lp eligible");
            registry.bindParentForLp(user, parent);
        } else if (parent != address(0)) {
            require(registry.inviterOf(user) == parent, "parent mismatch");
        }
    }

    receive() external payable {}
}

