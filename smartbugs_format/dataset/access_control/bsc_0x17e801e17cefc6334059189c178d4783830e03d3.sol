// File: @openzeppelin/contracts/utils/Context.sol
// SPDX-License-Identifier: MIT
// OpenZeppelin Contracts v4.4.1 (utils/Context.sol)

pragma solidity ^0.8.0;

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
abstract contract Context {
    function _msgSender() internal view virtual returns (address) {
        return msg.sender;
    }

    function _msgData() internal view virtual returns (bytes calldata) {
        return msg.data;
    }
}

// File: @openzeppelin/contracts/access/Ownable.sol
// SPDX-License: MIT
// OpenZeppelin Contracts v4.4.1 (access/Ownable.sol)

pragma solidity ^0.8.0;



/**
 * @dev Contract module which provides a basic access control mechanism, where
 * there is an account (an owner) that can be granted exclusive access to
 * specific functions.
 *
 * By default, the owner account will be the one that deploys the contract. This
 * can later be changed with {transferOwnership}.
 *
 * This module is used through inheritance. It will make available the modifier
 * `onlyOwner`, which can be applied to your functions to restrict their use to
 * the owner.
 */
abstract contract Ownable is Context {
    address private _owner;

    event OwnershipTransferred(address indexed previousOwner, address indexed newOwner);

    /**
     * @dev Initializes the contract setting the deployer as the initial owner.
     */
    constructor() {
        _transferOwnership(_msgSender());
    }

    /**
     * @dev Returns the address of the current owner.
     */
    function owner() public view virtual returns (address) {
        return _owner;
    }

    /**
     * @dev Throws if called by any account other than the owner.
     */
    modifier onlyOwner() {
        require(owner() == _msgSender(), "Ownable: caller is not the owner");
        _;
    }

    /**
     * @dev Leaves the contract without owner. It will not be possible to call
     * `onlyOwner` functions anymore. Can only be called by the current owner.
     *
     * NOTE: Renouncing ownership will leave the contract without an owner,
     * thereby removing any functionality that is only available to the owner.
     */
    function renounceOwnership() public virtual onlyOwner {
        _transferOwnership(address(0));
    }

    /**
     * @dev Transfers ownership of the contract to a new account (`newOwner`).
     * Can only be called by the current owner.
     */
    function transferOwnership(address newOwner) public virtual onlyOwner {
        require(newOwner != address(0), "Ownable: new owner is the zero address");
        _transferOwnership(newOwner);
    }

    /**
     * @dev Transfers ownership of the contract to a new account (`newOwner`).
     * Internal function without access restriction.
     */
    function _transferOwnership(address newOwner) internal virtual {
        address oldOwner = _owner;
        _owner = newOwner;
        emit OwnershipTransferred(oldOwner, newOwner);
    }
}

// File: @openzeppelin/contracts/token/ERC20/IERC20.sol
// SPDX-License: MIT
// OpenZeppelin Contracts v4.4.1 (token/ERC20/IERC20.sol)

pragma solidity ^0.8.0;

/**
 * @dev Interface of the ERC20 standard as defined in the EIP.
 */
interface IERC20 {
    /**
     * @dev Returns the amount of tokens in existence.
     */
    function totalSupply() external view returns (uint256);

    /**
     * @dev Returns the amount of tokens owned by `account`.
     */
    function balanceOf(address account) external view returns (uint256);

    /**
     * @dev Moves `amount` tokens from the caller's account to `recipient`.
     *
     * Returns a boolean value indicating whether the operation succeeded.
     *
     * Emits a {Transfer} event.
     */
    function transfer(address recipient, uint256 amount) external returns (bool);

    /**
     * @dev Returns the remaining number of tokens that `spender` will be
     * allowed to spend on behalf of `owner` through {transferFrom}. This is
     * zero by default.
     *
     * This value changes when {approve} or {transferFrom} are called.
     */
    function allowance(address owner, address spender) external view returns (uint256);

    /**
     * @dev Sets `amount` as the allowance of `spender` over the caller's tokens.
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
    function approve(address spender, uint256 amount) external returns (bool);

    /**
     * @dev Moves `amount` tokens from `sender` to `recipient` using the
     * allowance mechanism. `amount` is then deducted from the caller's
     * allowance.
     *
     * Returns a boolean value indicating whether the operation succeeded.
     *
     * Emits a {Transfer} event.
     */
    function transferFrom(
        address sender,
        address recipient,
        uint256 amount
    ) external returns (bool);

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
}

// File: @openzeppelin/contracts/token/ERC20/extensions/IERC20Metadata.sol
// SPDX-License: MIT
// OpenZeppelin Contracts v4.4.1 (token/ERC20/extensions/IERC20Metadata.sol)

pragma solidity ^0.8.0;



/**
 * @dev Interface for the optional metadata functions from the ERC20 standard.
 *
 * _Available since v4.1._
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

// File: @openzeppelin/contracts/token/ERC20/ERC20.sol
// SPDX-License: MIT
// OpenZeppelin Contracts v4.4.1 (token/ERC20/ERC20.sol)

pragma solidity ^0.8.0;





/**
 * @dev Implementation of the {IERC20} interface.
 *
 * This implementation is agnostic to the way tokens are created. This means
 * that a supply mechanism has to be added in a derived contract using {_mint}.
 * For a generic mechanism see {ERC20PresetMinterPauser}.
 *
 * TIP: For a detailed writeup see our guide
 * https://forum.zeppelin.solutions/t/how-to-implement-erc20-supply-mechanisms/226[How
 * to implement supply mechanisms].
 *
 * We have followed general OpenZeppelin Contracts guidelines: functions revert
 * instead returning `false` on failure. This behavior is nonetheless
 * conventional and does not conflict with the expectations of ERC20
 * applications.
 *
 * Additionally, an {Approval} event is emitted on calls to {transferFrom}.
 * This allows applications to reconstruct the allowance for all accounts just
 * by listening to said events. Other implementations of the EIP may not emit
 * these events, as it isn't required by the specification.
 *
 * Finally, the non-standard {decreaseAllowance} and {increaseAllowance}
 * functions have been added to mitigate the well-known issues around setting
 * allowances. See {IERC20-approve}.
 */
contract ERC20 is Context, IERC20, IERC20Metadata {
    mapping(address => uint256) private _balances;

    mapping(address => mapping(address => uint256)) private _allowances;

    uint256 private _totalSupply;

    string private _name;
    string private _symbol;

    /**
     * @dev Sets the values for {name} and {symbol}.
     *
     * The default value of {decimals} is 18. To select a different value for
     * {decimals} you should overload it.
     *
     * All two of these values are immutable: they can only be set once during
     * construction.
     */
    constructor(string memory name_, string memory symbol_) {
        _name = name_;
        _symbol = symbol_;
    }

    /**
     * @dev Returns the name of the token.
     */
    function name() public view virtual override returns (string memory) {
        return _name;
    }

    /**
     * @dev Returns the symbol of the token, usually a shorter version of the
     * name.
     */
    function symbol() public view virtual override returns (string memory) {
        return _symbol;
    }

    /**
     * @dev Returns the number of decimals used to get its user representation.
     * For example, if `decimals` equals `2`, a balance of `505` tokens should
     * be displayed to a user as `5.05` (`505 / 10 ** 2`).
     *
     * Tokens usually opt for a value of 18, imitating the relationship between
     * Ether and Wei. This is the value {ERC20} uses, unless this function is
     * overridden;
     *
     * NOTE: This information is only used for _display_ purposes: it in
     * no way affects any of the arithmetic of the contract, including
     * {IERC20-balanceOf} and {IERC20-transfer}.
     */
    function decimals() public view virtual override returns (uint8) {
        return 18;
    }

    /**
     * @dev See {IERC20-totalSupply}.
     */
    function totalSupply() public view virtual override returns (uint256) {
        return _totalSupply;
    }

    /**
     * @dev See {IERC20-balanceOf}.
     */
    function balanceOf(address account) public view virtual override returns (uint256) {
        return _balances[account];
    }

    /**
     * @dev See {IERC20-transfer}.
     *
     * Requirements:
     *
     * - `recipient` cannot be the zero address.
     * - the caller must have a balance of at least `amount`.
     */
    function transfer(address recipient, uint256 amount) public virtual override returns (bool) {
        _transfer(_msgSender(), recipient, amount);
        return true;
    }

    /**
     * @dev See {IERC20-allowance}.
     */
    function allowance(address owner, address spender) public view virtual override returns (uint256) {
        return _allowances[owner][spender];
    }

    /**
     * @dev See {IERC20-approve}.
     *
     * Requirements:
     *
     * - `spender` cannot be the zero address.
     */
    function approve(address spender, uint256 amount) public virtual override returns (bool) {
        _approve(_msgSender(), spender, amount);
        return true;
    }

    /**
     * @dev See {IERC20-transferFrom}.
     *
     * Emits an {Approval} event indicating the updated allowance. This is not
     * required by the EIP. See the note at the beginning of {ERC20}.
     *
     * Requirements:
     *
     * - `sender` and `recipient` cannot be the zero address.
     * - `sender` must have a balance of at least `amount`.
     * - the caller must have allowance for ``sender``'s tokens of at least
     * `amount`.
     */
    function transferFrom(
        address sender,
        address recipient,
        uint256 amount
    ) public virtual override returns (bool) {
        _transfer(sender, recipient, amount);

        uint256 currentAllowance = _allowances[sender][_msgSender()];
        require(currentAllowance >= amount, "ERC20: transfer amount exceeds allowance");
        unchecked {
            _approve(sender, _msgSender(), currentAllowance - amount);
        }

        return true;
    }

    /**
     * @dev Atomically increases the allowance granted to `spender` by the caller.
     *
     * This is an alternative to {approve} that can be used as a mitigation for
     * problems described in {IERC20-approve}.
     *
     * Emits an {Approval} event indicating the updated allowance.
     *
     * Requirements:
     *
     * - `spender` cannot be the zero address.
     */
    function increaseAllowance(address spender, uint256 addedValue) public virtual returns (bool) {
        _approve(_msgSender(), spender, _allowances[_msgSender()][spender] + addedValue);
        return true;
    }

    /**
     * @dev Atomically decreases the allowance granted to `spender` by the caller.
     *
     * This is an alternative to {approve} that can be used as a mitigation for
     * problems described in {IERC20-approve}.
     *
     * Emits an {Approval} event indicating the updated allowance.
     *
     * Requirements:
     *
     * - `spender` cannot be the zero address.
     * - `spender` must have allowance for the caller of at least
     * `subtractedValue`.
     */
    function decreaseAllowance(address spender, uint256 subtractedValue) public virtual returns (bool) {
        uint256 currentAllowance = _allowances[_msgSender()][spender];
        require(currentAllowance >= subtractedValue, "ERC20: decreased allowance below zero");
        unchecked {
            _approve(_msgSender(), spender, currentAllowance - subtractedValue);
        }

        return true;
    }

    /**
     * @dev Moves `amount` of tokens from `sender` to `recipient`.
     *
     * This internal function is equivalent to {transfer}, and can be used to
     * e.g. implement automatic token fees, slashing mechanisms, etc.
     *
     * Emits a {Transfer} event.
     *
     * Requirements:
     *
     * - `sender` cannot be the zero address.
     * - `recipient` cannot be the zero address.
     * - `sender` must have a balance of at least `amount`.
     */
    function _transfer(
        address sender,
        address recipient,
        uint256 amount
    ) internal virtual {
        require(sender != address(0), "ERC20: transfer from the zero address");
        require(recipient != address(0), "ERC20: transfer to the zero address");

        _beforeTokenTransfer(sender, recipient, amount);

        uint256 senderBalance = _balances[sender];
        require(senderBalance >= amount, "ERC20: transfer amount exceeds balance");
        unchecked {
            _balances[sender] = senderBalance - amount;
        }
        _balances[recipient] += amount;

        emit Transfer(sender, recipient, amount);

        _afterTokenTransfer(sender, recipient, amount);
    }

    /** @dev Creates `amount` tokens and assigns them to `account`, increasing
     * the total supply.
     *
     * Emits a {Transfer} event with `from` set to the zero address.
     *
     * Requirements:
     *
     * - `account` cannot be the zero address.
     */
    function _mint(address account, uint256 amount) internal virtual {
        require(account != address(0), "ERC20: mint to the zero address");

        _beforeTokenTransfer(address(0), account, amount);

        _totalSupply += amount;
        _balances[account] += amount;
        emit Transfer(address(0), account, amount);

        _afterTokenTransfer(address(0), account, amount);
    }

    /**
     * @dev Destroys `amount` tokens from `account`, reducing the
     * total supply.
     *
     * Emits a {Transfer} event with `to` set to the zero address.
     *
     * Requirements:
     *
     * - `account` cannot be the zero address.
     * - `account` must have at least `amount` tokens.
     */
    function _burn(address account, uint256 amount) internal virtual {
        require(account != address(0), "ERC20: burn from the zero address");

        _beforeTokenTransfer(account, address(0), amount);

        uint256 accountBalance = _balances[account];
        require(accountBalance >= amount, "ERC20: burn amount exceeds balance");
        unchecked {
            _balances[account] = accountBalance - amount;
        }
        _totalSupply -= amount;

        emit Transfer(account, address(0), amount);

        _afterTokenTransfer(account, address(0), amount);
    }

    /**
     * @dev Sets `amount` as the allowance of `spender` over the `owner` s tokens.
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
     */
    function _approve(
        address owner,
        address spender,
        uint256 amount
    ) internal virtual {
        require(owner != address(0), "ERC20: approve from the zero address");
        require(spender != address(0), "ERC20: approve to the zero address");

        _allowances[owner][spender] = amount;
        emit Approval(owner, spender, amount);
    }

    /**
     * @dev Hook that is called before any transfer of tokens. This includes
     * minting and burning.
     *
     * Calling conditions:
     *
     * - when `from` and `to` are both non-zero, `amount` of ``from``'s tokens
     * will be transferred to `to`.
     * - when `from` is zero, `amount` tokens will be minted for `to`.
     * - when `to` is zero, `amount` of ``from``'s tokens will be burned.
     * - `from` and `to` are never both zero.
     *
     * To learn more about hooks, head to xref:ROOT:extending-contracts.adoc#using-hooks[Using Hooks].
     */
    function _beforeTokenTransfer(
        address from,
        address to,
        uint256 amount
    ) internal virtual {}

    /**
     * @dev Hook that is called after any transfer of tokens. This includes
     * minting and burning.
     *
     * Calling conditions:
     *
     * - when `from` and `to` are both non-zero, `amount` of ``from``'s tokens
     * has been transferred to `to`.
     * - when `from` is zero, `amount` tokens have been minted for `to`.
     * - when `to` is zero, `amount` of ``from``'s tokens have been burned.
     * - `from` and `to` are never both zero.
     *
     * To learn more about hooks, head to xref:ROOT:extending-contracts.adoc#using-hooks[Using Hooks].
     */
    function _afterTokenTransfer(
        address from,
        address to,
        uint256 amount
    ) internal virtual {}
}

// File: @uniswap/v2-core/contracts/interfaces/IUniswapV2Pair.sol
pragma solidity >=0.5.0;

interface IUniswapV2Pair {
    event Approval(address indexed owner, address indexed spender, uint value);
    event Transfer(address indexed from, address indexed to, uint value);

    function name() external pure returns (string memory);
    function symbol() external pure returns (string memory);
    function decimals() external pure returns (uint8);
    function totalSupply() external view returns (uint);
    function balanceOf(address owner) external view returns (uint);
    function allowance(address owner, address spender) external view returns (uint);

    function approve(address spender, uint value) external returns (bool);
    function transfer(address to, uint value) external returns (bool);
    function transferFrom(address from, address to, uint value) external returns (bool);

    function DOMAIN_SEPARATOR() external view returns (bytes32);
    function PERMIT_TYPEHASH() external pure returns (bytes32);
    function nonces(address owner) external view returns (uint);

    function permit(address owner, address spender, uint value, uint deadline, uint8 v, bytes32 r, bytes32 s) external;

    event Mint(address indexed sender, uint amount0, uint amount1);
    event Burn(address indexed sender, uint amount0, uint amount1, address indexed to);
    event Swap(
        address indexed sender,
        uint amount0In,
        uint amount1In,
        uint amount0Out,
        uint amount1Out,
        address indexed to
    );
    event Sync(uint112 reserve0, uint112 reserve1);

    function MINIMUM_LIQUIDITY() external pure returns (uint);
    function factory() external view returns (address);
    function token0() external view returns (address);
    function token1() external view returns (address);
    function getReserves() external view returns (uint112 reserve0, uint112 reserve1, uint32 blockTimestampLast);
    function price0CumulativeLast() external view returns (uint);
    function price1CumulativeLast() external view returns (uint);
    function kLast() external view returns (uint);

    function mint(address to) external returns (uint liquidity);
    function burn(address to) external returns (uint amount0, uint amount1);
    function swap(uint amount0Out, uint amount1Out, address to, bytes calldata data) external;
    function skim(address to) external;
    function sync() external;

    function initialize(address, address) external;
}

// File: @uniswap/v2-periphery/contracts/interfaces/IWETH.sol
pragma solidity >=0.5.0;

interface IWETH {
    function deposit() external payable;
    function transfer(address to, uint value) external returns (bool);
    function withdraw(uint) external;
}

// File: contracts/BonfireSwap.sol
// SPDX-License: GPL-3.0

pragma solidity >=0.8.7;







interface ITransferLogbook {
    function commissionedEvent(address sender, address token, uint amount, uint amountIn, uint amountOut, string memory message) external returns (uint index);
    function commissionedEventUpdate(address sender, uint index, uint amountUpdate, uint amountInUpdate, uint amountOutUpdate, string memory message) external;
}

interface IBonfireMagic {
    function computeSwapAmounts(uint balanceA, uint balanceB, uint reserveA, uint reserveB, uint pancakeSwapFeePermille) external view returns (uint amountAOut, uint amountBOut);
    function computeSwapAmountsWithReflection(uint balanceA, uint balanceB, uint reserveA, uint reserveB, uint reflectionB, uint totalSupplyB, uint pancakeSwapFeePermille) external view returns (uint amountAOut, uint amountBOut);
}

contract BonfireSwap is Ownable {
    bytes4 private constant TRANSFER = bytes4(keccak256(bytes('transfer(address,uint256)')));
    bytes4 private constant TRANSFERFROM = bytes4(keccak256(bytes('transferFrom(address,address,uint256)')));
    ITransferLogbook public constant logbook = ITransferLogbook(0x5b7D3F54B004eD2634C1360102E43cD0d22686FD );
    IWETH public constant WETH = IWETH(0xbb4CdB9CBd36B01bD1cBaEBF2De08d9173bc095c);
    address public constant tokenAddress = 0x5e90253fbae4Dab78aa351f4E6fed08A64AB5590;
    address public constant pancakePair = 0xD3F478F0d5E98b01f757bc6cB54Db4C00b9838f2;
    uint public constant reflection = 5;
    uint public constant totalTax = 10;
    uint public constant pancakeSwapFeePermille = 2;

    IBonfireMagic public magic = IBonfireMagic(0xf33D46ecBB9fEdF80F8fEeBa8eb9d3c1053d3f91);
    event BonfireMagicUpdate(address _magic);

    uint public minimumSkimAmount = 1e6 * 1e9;

    address[] public pools;

    modifier ensure(uint deadline) {
        require(deadline >= block.timestamp, 'UniswapV2Router: EXPIRED');
        _;
    }

    function setBonfireMagic(address _magic) public onlyOwner {
        magic = IBonfireMagic(_magic);
        emit BonfireMagicUpdate(_magic);
    }

    function setMinimumSkimAmount(uint minAmount) public onlyOwner {
        minimumSkimAmount = minAmount;
    }

    function setPool(address pool, bool enabled) public onlyOwner {
        for (uint i=0; i<pools.length; i++) {
            if (pools[i] == pool) {
                if (!enabled) {
                    pools[i] = pools[pools.length-1];
                    pools.pop();
                }
                return;
            }
        }
        if (enabled) pools.push(pool);
    }

    function skimPotential(address pool) public view returns (uint amountEstimation) {
        uint reserve;
        if (IUniswapV2Pair(pool).token0() == tokenAddress) {
            (reserve,,) = IUniswapV2Pair(pool).getReserves();
        } else {
            (,reserve,) = IUniswapV2Pair(pool).getReserves();
        }
        uint potential = IERC20(tokenAddress).balanceOf(pool) - reserve;
        amountEstimation = potential - (potential * totalTax / 100);
    }

    function skimPools(address beneficiary) public returns (uint amountAOut, uint amountBOut) {
        for (uint8 i=0; i<pools.length; i++) {
            if (skimPotential(pools[i]) >= minimumSkimAmount) {
                (uint a0, uint a1) = skimPool(pools[i], beneficiary);
                if (IUniswapV2Pair(pools[i]).token0() == tokenAddress) {
                    amountAOut += a0;
                    amountBOut += a1;
                } else {
                    amountAOut += a1;
                    amountBOut += a0;
                }
            }
        }
    }

    function skimPool(address pool, address beneficiary) public returns (uint amountAOut, uint amountBOut) {
        (amountAOut, amountBOut) = _enactSwap(address(WETH), 0, reflection, beneficiary, pool);
    }

    function transfer(address to, uint amountAIn, address beneficiary, uint deadline) public ensure(deadline) returns (uint amountAOut, uint amountBOut) {
        _safeTransferFrom(tokenAddress, to, pancakePair, amountAIn);
        (amountAOut, amountBOut) = skimPools(beneficiary);
    }

    function simpleTransfer(address to, uint amountAIn, address beneficiary) public returns (uint amountAOut, uint amountBOut) {
        return transfer(to, amountAIn, beneficiary, block.timestamp);
    }

    function loggedTransfer(address to, uint amountAIn, address beneficiary, uint deadline, string memory purpose) public ensure(deadline) returns (uint amountAOut, uint amountBOut) {
        _safeTransferFrom(tokenAddress, to, pancakePair, amountAIn);
        (amountAOut, amountBOut) = skimPools(beneficiary);
        logbook.commissionedEvent(to, tokenAddress, amountAIn, amountAOut, amountBOut, purpose);
    }

    function simpleLoggedTransfer(address to, uint amountAIn, address beneficiary, string memory purpose) public returns (uint amountAOut, uint amountBOut) {
        return loggedTransfer(to, amountAIn, beneficiary, block.timestamp, purpose);
    }

    function buy(uint minAmountOut, address to, uint deadline) public payable ensure(deadline) returns (uint amountAOut, uint amountBOut) {
        uint amountAIn = msg.value;
        WETH.deposit{value: amountAIn}();
        _safeTransfer(address(WETH), pancakePair, amountAIn);
        (amountAOut, amountBOut) = _enactSwap(address(WETH), minAmountOut, reflection, to, pancakePair);
    }

    function simpleBuy(uint minAmountOut) public payable returns (uint amountAOut, uint amountBOut) {
        return buy(minAmountOut, msg.sender, block.timestamp);
    }

    function loggedBuy(uint minAmountOut, address to, uint deadline, string memory purpose) public payable ensure(deadline) returns (uint amountAOut, uint amountBOut) {
        uint amountAIn = msg.value;
        (amountAOut, amountBOut) = buy(minAmountOut, to, deadline);
        logbook.commissionedEvent(to, tokenAddress, amountAIn, amountAOut, amountBOut, purpose);
    }
    
    function simpleLoggedBuy(uint minAmountOut, string memory purpose) public payable returns (uint amountAOut, uint amountBOut) {
        return loggedBuy(minAmountOut, msg.sender, block.timestamp, purpose);
    }

    function sell(uint amountAIn, uint minAmountOut, address payable to, uint deadline) public ensure(deadline) returns (uint amountAOut, uint amountBOut) {
        _safeTransferFrom(tokenAddress, msg.sender, pancakePair, amountAIn);
        (amountAOut, amountBOut) = _enactSwap(tokenAddress, minAmountOut, 0, address(this), pancakePair);
        WETH.withdraw(amountBOut);
        to.transfer(amountBOut);
    }

    function simpleSell(uint amount, uint minAmountOut) public returns (uint amountAOut, uint amountBOut) {
        return sell(amount, minAmountOut, payable(msg.sender), block.timestamp);
    }

    function loggedSell(uint amountAIn, uint minAmountOut, address payable to, uint deadline, string memory purpose) public ensure(deadline) returns (uint amountAOut, uint amountBOut) {
        _safeTransferFrom(tokenAddress, msg.sender, pancakePair, amountAIn);
        (amountAOut, amountBOut) = _enactSwap(tokenAddress, minAmountOut, 0, address(this), pancakePair);
        WETH.withdraw(amountBOut);
        to.transfer(amountBOut);
        logbook.commissionedEvent(to, tokenAddress, amountAIn, amountAOut, amountBOut, purpose);
    }

    function simpleLoggedSell(uint amount, uint minAmountOut, string memory purpose) public returns (uint amountAOut, uint amountBOut) {
        return loggedSell(amount, minAmountOut, payable(msg.sender), block.timestamp, purpose);
    }

    function _safeTransferFrom(address token, address from, address to, uint amount) internal {
        (bool success, bytes memory data) = token.call(abi.encodeWithSelector(TRANSFERFROM, from, to, amount));
        require(success && (data.length == 0 || abi.decode(data, (bool))), 'BonfireSwap: TRANSFERFROM_FAILED');
    }
    
    function _safeTransfer(address token, address to, uint value) internal {
        (bool success, bytes memory data) = token.call(abi.encodeWithSelector(TRANSFER, to, value));
        require(success && (data.length == 0 || abi.decode(data, (bool))), 'BonfireSwap: TRANSFER_FAILED');
    }

    function _enactSwap(address tokenAAddress, uint minAmountOut, uint reflectionB, address to, address uniswapPair) internal returns (uint amountAOut, uint amountBOut) {
        IUniswapV2Pair pair = IUniswapV2Pair(uniswapPair);
        if (pair.token0() == tokenAAddress) {
            uint balanceA;
            uint balanceB;
            uint reserveA;
            uint reserveB;
            balanceA = IERC20(pair.token0()).balanceOf(uniswapPair);
            balanceB = IERC20(pair.token1()).balanceOf(uniswapPair);
            (reserveA, reserveB, ) = pair.getReserves();
            if (reflectionB > 0) {
                (amountAOut, amountBOut) = magic.computeSwapAmountsWithReflection(balanceA, balanceB, reserveA, reserveB, reflectionB, IERC20(pair.token1()).totalSupply(), pancakeSwapFeePermille);
            } else {
                (amountAOut, amountBOut) = magic.computeSwapAmounts(balanceA, balanceB, reserveA, reserveB, pancakeSwapFeePermille);
            }
        } else {
            uint balanceA;
            uint balanceB;
            uint reserveA;
            uint reserveB;
            balanceB = IERC20(pair.token0()).balanceOf(uniswapPair);
            balanceA = IERC20(pair.token1()).balanceOf(uniswapPair);
            (reserveB, reserveA, ) = pair.getReserves();
            if (reflectionB > 0) {
                (amountAOut, amountBOut) = magic.computeSwapAmountsWithReflection(balanceA, balanceB, reserveA, reserveB, reflectionB, IERC20(pair.token0()).totalSupply(), pancakeSwapFeePermille);
            } else {
                (amountAOut, amountBOut) = magic.computeSwapAmounts(balanceA, balanceB, reserveA, reserveB, pancakeSwapFeePermille);
            }
        }
        uint gains;
        if (pair.token0() == tokenAAddress) {
            gains = IERC20(pair.token1()).balanceOf(to);
            pair.swap(amountAOut, amountBOut, to, new bytes(0));
            gains = IERC20(pair.token1()).balanceOf(to) - gains;
        } else {
            gains = IERC20(pair.token0()).balanceOf(to);
            pair.swap(amountBOut, amountAOut, to, new bytes(0));
            gains = IERC20(pair.token0()).balanceOf(to) - gains;
        }
        require (gains >= minAmountOut, "BonfireSwap: MinOut not met.");
    }

    function getAmountOut(uint amountIn, uint reserveIn, uint reserveOut) internal pure returns (uint amountOut) {
        require(amountIn > 0, "BonfireSwap: insufficient input amount.");
        require(reserveIn > 0 && reserveOut > 0, "BonfireSwap: insufficient liquidity.");
        uint amountInWithFee = amountIn * 998;
        uint numerator = amountInWithFee * reserveOut;
        uint denominator = reserveIn * 1000 + amountInWithFee;
        amountOut = numerator / denominator;
    }

    function pancakeQuoteBuy(uint amountA) public view returns (uint amountB) {
        IUniswapV2Pair pair = IUniswapV2Pair(pancakePair);
        (uint reserveA, uint reserveB, ) = pair.getReserves();
        if (pair.token0() == tokenAddress) (reserveA, reserveB) = (reserveB, reserveA);
        amountB = getAmountOut(amountA, reserveA, reserveB);
    }

    function taxedQuoteBuy(uint amountA) public view returns (uint amountB) {
        return pancakeQuoteBuy(amountA)*(100-totalTax)/100;
    }

    function bonfireQuoteBuy(uint amountA) public view returns (uint amountB) {
        IERC20 token = IERC20(tokenAddress);
        uint quoteB = pancakeQuoteBuy(amountA);
        uint quoteBReduced = quoteB * (100-totalTax) / 100;
        uint pairReflection = quoteB * reflection * (quoteBReduced+token.balanceOf(pancakePair)) / (100 * token.totalSupply());
        amountB = quoteBReduced + pairReflection;
    }

    function pancakeQuoteSell(uint amountA) public view returns (uint amountB) {
        IUniswapV2Pair pair = IUniswapV2Pair(pancakePair);
        (uint reserveA, uint reserveB, ) = pair.getReserves();
        if (pair.token1() == tokenAddress) (reserveA, reserveB) = (reserveB, reserveA);
        amountB = getAmountOut(amountA, reserveA, reserveB);
    }

    function taxedQuoteSell(uint amountA) public view returns (uint amountB) {
        amountB = pancakeQuoteSell(amountA*(100-totalTax)/100);
    }

    function bonfireQuoteSell(uint amountA) public view returns (uint amountB) {
        IERC20 token = IERC20(tokenAddress);
        uint amountAReduced = amountA * (100-totalTax) / 100;
        uint pairReflection = amountA * reflection * (amountAReduced + token.balanceOf(pancakePair)) / (100 * token.totalSupply());
        amountB = pancakeQuoteSell(amountAReduced + pairReflection);
    }

    function pairStats() public view returns (uint balance0, uint reserve0, uint balance1, uint reserve1) {
        IUniswapV2Pair pair = IUniswapV2Pair(pancakePair);
        balance0 = IERC20(pair.token0()).balanceOf(pancakePair);
        balance1 = IERC20(pair.token1()).balanceOf(pancakePair);
        (reserve0, reserve1, ) = pair.getReserves();
    }

    receive() external payable {}

    function withdrawETH(address payable to, uint256 amount) external onlyOwner {
        to.transfer(amount);
    }

    function withdrawAllETH(address payable to) external onlyOwner {
        to.transfer(address(this).balance);
    }

    function withdrawToken(address _tokenAddress, address to, uint256 amount) external onlyOwner {
        ERC20 token = ERC20(_tokenAddress);
        token.transfer(to, amount);
    }

    function withdrawAllToken(address _tokenAddress, address to) external onlyOwner {
        ERC20 token = ERC20(_tokenAddress);
        token.transfer(to, token.balanceOf(address(this)));
    }

}



